"""
Agent Orchestrator using LangGraph
Multi-agent system for autonomous CI/CD healing
"""
import time
import json
import logging
import tempfile
import shutil
from datetime import datetime
from typing import Dict, List, TypedDict, Annotated
from pathlib import Path

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI

from .repo_service import RepoService
from .git_service import GitService, GitServiceError
from .docker_service import DockerService, DockerServiceError
from .error_parser import ErrorParser
from .fix_generator import FixGenerator
from .scoring_service import ScoringService
from ..utils.branch_namer import generate_branch_name
from ..config import settings

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State shared across all agents in the workflow"""
    # Input
    repository_url: str
    team_name: str
    team_leader: str
    
    # Repository
    repo_path: str
    branch_name: str
    
    # Execution
    iteration: int
    max_iterations: int
    
    # Test results
    test_success: bool
    test_logs: str
    
    # Errors
    errors: List[Dict]
    total_failures: int
    
    # Fixes
    fixes_applied: int
    fixes: List[Dict]
    
    # Timeline
    timeline: List[Dict]
    
    # Final results
    status: str
    score: int
    execution_time: float
    
    # Control flow
    should_retry: bool
    error_message: str


class AgentOrchestrator:
    """
    LangGraph-based multi-agent orchestrator for CI/CD healing.
    
    Agents:
    - Repo Agent: Clone and setup repository
    - Test Agent: Run tests in Docker
    - Error Analyzer Agent: Parse and categorize errors
    - Fix Agent: Generate fixes using AI
    - Git Agent: Commit and push changes
    - CI Agent: Monitor CI/CD pipeline
    - Score Agent: Calculate final score
    
    Workflow:
    START → Clone Repo → Run Tests → Parse Errors → Generate Fix → 
    Apply Fix → Commit → Re-run Tests → Check pass?
    YES → Score
    NO → Retry (limit 5)
    """
    
    def __init__(self, repository_url: str, team_name: str, team_leader: str, 
                 run_id: int = None, websocket_callback=None):
        """
        Initialize orchestrator.
        
        Args:
            repository_url: GitHub repository URL
            team_name: Team name
            team_leader: Team leader name
            run_id: Database run ID for WebSocket updates
            websocket_callback: Async callback function for WebSocket updates
        """
        self.repository_url = repository_url
        self.team_name = team_name
        self.team_leader = team_leader
        self.run_id = run_id
        self.websocket_callback = websocket_callback
        
        # Generate branch name
        self.branch_name = generate_branch_name(team_name, team_leader)
        
        # Initialize services
        self.docker_service = None
        self.error_parser = ErrorParser()
        self.fix_generator = FixGenerator()
        self.scoring_service = ScoringService()
        
        # Initialize LLM
        if not settings.OPENAI_API_KEY and not settings.GEMINI_API_KEY:
            raise ValueError("OPENAI_API_KEY or GEMINI_API_KEY must be set in environment")
        
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            openai_api_key=settings.OPENAI_API_KEY
        ) if settings.OPENAI_API_KEY else None
        
        # Build workflow graph
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """
        Build LangGraph state graph for the workflow.
        
        Returns:
            Compiled state graph
        """
        # Create state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes (agents)
        workflow.add_node("repo_agent", self.repo_agent)
        workflow.add_node("test_agent", self.test_agent)
        workflow.add_node("error_analyzer_agent", self.error_analyzer_agent)
        workflow.add_node("fix_agent", self.fix_agent)
        workflow.add_node("git_agent", self.git_agent)
        workflow.add_node("score_agent", self.score_agent)
        
        # Define edges (workflow)
        workflow.set_entry_point("repo_agent")
        workflow.add_edge("repo_agent", "test_agent")
        
        # Conditional edge after test_agent
        workflow.add_conditional_edges(
            "test_agent",
            self._should_continue_after_tests,
            {
                "analyze_errors": "error_analyzer_agent",
                "score": "score_agent"
            }
        )
        
        workflow.add_edge("error_analyzer_agent", "fix_agent")
        workflow.add_edge("fix_agent", "git_agent")
        
        # Conditional edge after git_agent (retry or score)
        workflow.add_conditional_edges(
            "git_agent",
            self._should_retry,
            {
                "retry": "test_agent",
                "score": "score_agent"
            }
        )
        
        workflow.add_edge("score_agent", END)
        
        return workflow.compile()
    
    def _should_continue_after_tests(self, state: AgentState) -> str:
        """Decide whether to analyze errors or calculate score"""
        if state["test_success"]:
            return "score"
        return "analyze_errors"
    
    def _should_retry(self, state: AgentState) -> str:
        """Decide whether to retry or calculate score"""
        if state["iteration"] >= state["max_iterations"]:
            return "score"
        if state["test_success"]:
            return "score"
        return "retry"
    
    async def _send_websocket_update(self, state: AgentState, stage: str):
        """
        Send real-time update via WebSocket
        
        Args:
            state: Current agent state
            stage: Current stage name
        """
        if not self.websocket_callback or not self.run_id:
            return
        
        # Calculate bug distribution
        bug_distribution = {
            "LINTING": 0,
            "SYNTAX": 0,
            "LOGIC": 0,
            "TYPE_ERROR": 0,
            "IMPORT": 0,
            "INDENTATION": 0
        }
        
        for error in state.get("errors", []):
            bug_type = error.get("bug_type", "UNKNOWN")
            if bug_type in bug_distribution:
                bug_distribution[bug_type] += 1
        
        # Build update message
        update = {
            "stage": stage,
            "iteration": state.get("iteration", 0),
            "total_failures": state.get("total_failures", 0),
            "fixes_applied": state.get("fixes_applied", 0),
            "score": state.get("score", 0),
            "status": state.get("status", "RUNNING"),
            "ci_timeline": state.get("timeline", []),
            "bug_distribution": bug_distribution
        }
        
        try:
            await self.websocket_callback(self.run_id, update)
        except Exception as e:
            logger.error(f"Failed to send WebSocket update: {e}")
        if state["should_retry"] and state["iteration"] < state["max_iterations"]:
            return "retry"
        return "score"
    
    def repo_agent(self, state: AgentState) -> AgentState:
        """
        Repo Agent: Clone repository and create branch.
        """
        logger.info("🔄 Repo Agent: Cloning repository...")
        
        try:
            # Create temporary directory
            temp_dir = tempfile.mkdtemp(prefix="cicd_healing_")
            state["repo_path"] = temp_dir
            
            # Clone repository
            repo_service = RepoService(
                self.repository_url,
                self.branch_name
            )
            
            repo_path = repo_service.clone(target_dir=temp_dir)
            
            # Create branch on GitHub
            git_service = GitService(
                self.repository_url,
                self.branch_name,
                local_path=repo_path
            )
            git_service.create_branch()
            
            # Checkout branch locally
            git_service.checkout_branch()
            
            state["timeline"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "event": "Repository cloned",
                "details": f"Cloned to {repo_path}, branch: {self.branch_name}"
            })
            
            logger.info(f"✅ Repository cloned to: {repo_path}")
            
        except Exception as e:
            logger.error(f"❌ Repo Agent failed: {e}")
            state["error_message"] = f"Failed to clone repository: {str(e)}"
            state["status"] = "FAILED"
        
        return state
    
    def test_agent(self, state: AgentState) -> AgentState:
        """
        Test Agent: Run tests in Docker container.
        """
        iteration = state["iteration"]
        logger.info(f"🧪 Test Agent: Running tests (iteration {iteration})...")
        
        try:
            # Initialize Docker service if not already done
            if not self.docker_service:
                self.docker_service = DockerService()
            
            # Run pytest
            result = self.docker_service.run_pytest(
                state["repo_path"],
                timeout=120
            )
            
            state["test_success"] = result["success"]
            state["test_logs"] = result["logs"]
            
            if result["success"]:
                state["timeline"].append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "event": f"Tests passed (iteration {iteration})",
                    "details": "All tests successful"
                })
                logger.info("✅ All tests passed!")
            else:
                state["timeline"].append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "event": f"Tests failed (iteration {iteration})",
                    "details": "Errors detected"
                })
                logger.warning("⚠️  Tests failed")
            
        except DockerServiceError as e:
            logger.error(f"❌ Test Agent failed: {e}")
            state["test_success"] = False
            state["test_logs"] = str(e)
            state["error_message"] = f"Docker service error: {str(e)}"
        
        return state
    
    def error_analyzer_agent(self, state: AgentState) -> AgentState:
        """
        Error Analyzer Agent: Parse test logs and categorize errors.
        """
        logger.info("🔍 Error Analyzer Agent: Parsing errors...")
        
        try:
            # Parse errors from test logs
            errors = self.error_parser.parse(state["test_logs"])
            
            state["errors"] = errors
            state["total_failures"] = len(errors)
            
            # Get error summary
            summary = self.error_parser.get_error_summary(errors)
            
            state["timeline"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "event": f"Errors analyzed",
                "details": f"Found {len(errors)} errors: {summary}"
            })
            
            logger.info(f"✅ Parsed {len(errors)} errors")
            
        except Exception as e:
            logger.error(f"❌ Error Analyzer Agent failed: {e}")
            state["errors"] = []
            state["error_message"] = f"Failed to parse errors: {str(e)}"
        
        return state
    
    def fix_agent(self, state: AgentState) -> AgentState:
        """
        Fix Agent: Generate and apply fixes using AI.
        """
        logger.info("🔧 Fix Agent: Generating fixes...")
        
        try:
            errors = state["errors"]
            repo_path = state["repo_path"]
            
            if not errors:
                logger.warning("No errors to fix")
                return state
            
            # Generate fixes for each error
            applied_count = 0
            for error in errors[:10]:  # Limit to 10 errors per iteration
                try:
                    # Generate fix
                    fix = self.fix_generator.generate_fix(error, repo_path)
                    
                    if fix and fix.get("success"):
                        # Apply fix
                        self._apply_fix(repo_path, error, fix)
                        applied_count += 1
                        
                        # Record fix
                        state["fixes"].append({
                            "iteration": state["iteration"],
                            "bug_type": error["bug_type"],
                            "file": error["file"],
                            "line": error["line"],
                            "description": fix.get("description", ""),
                            "status": "applied"
                        })
                
                except Exception as e:
                    logger.error(f"Failed to apply fix for {error['file']}:{error['line']}: {e}")
            
            state["fixes_applied"] += applied_count
            
            state["timeline"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "event": f"Fixes applied",
                "details": f"Applied {applied_count} fixes"
            })
            
            logger.info(f"✅ Applied {applied_count} fixes")
            
        except Exception as e:
            logger.error(f"❌ Fix Agent failed: {e}")
            state["error_message"] = f"Failed to generate fixes: {str(e)}"
        
        return state
    
    def git_agent(self, state: AgentState) -> AgentState:
        """
        Git Agent: Commit and push changes.
        """
        logger.info("📤 Git Agent: Committing changes...")
        
        try:
            git_service = GitService(
                self.repository_url,
                self.branch_name,
                local_path=state["repo_path"]
            )
            
            # Commit and push
            iteration = state["iteration"]
            description = f"Applied {state['fixes_applied']} fixes in iteration {iteration}"
            
            committed = git_service.commit_and_push(description)
            
            if committed:
                state["timeline"].append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "event": f"Changes committed (iteration {iteration})",
                    "details": description
                })
                logger.info("✅ Changes committed and pushed")
            
            # Increment iteration
            state["iteration"] += 1
            
            # Decide if should retry
            state["should_retry"] = (
                state["fixes_applied"] > 0 and 
                state["iteration"] < state["max_iterations"]
            )
            
        except GitServiceError as e:
            logger.error(f"❌ Git Agent failed: {e}")
            state["error_message"] = f"Failed to commit changes: {str(e)}"
            state["should_retry"] = False
        
        return state
    
    def score_agent(self, state: AgentState) -> AgentState:
        """
        Score Agent: Calculate final score.
        """
        logger.info("📊 Score Agent: Calculating score...")
        
        try:
            # Determine status
            if state["test_success"]:
                status = "PASSED"
            elif state["iteration"] >= state["max_iterations"]:
                status = "MAX_ITERATIONS_REACHED"
            else:
                status = "FAILED"
            
            state["status"] = status
            
            # Calculate score
            score = self.scoring_service.calculate_score(
                ci_status="success" if state["test_success"] else "failed",
                iterations=state["iteration"],
                execution_time_seconds=state["execution_time"],
                total_commits=state["iteration"]
            )
            
            state["score"] = score["final_score"]
            
            state["timeline"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "event": "Scoring complete",
                "details": f"Final score: {score['final_score']}, Status: {status}"
            })
            
            logger.info(f"✅ Final score: {score['final_score']}")
            
        except Exception as e:
            logger.error(f"❌ Score Agent failed: {e}")
            state["score"] = 0
            state["error_message"] = f"Failed to calculate score: {str(e)}"
        
        return state
    
    def _apply_fix(self, repo_path: str, error: Dict, fix: Dict) -> None:
        """Apply generated fix to file"""
        try:
            file_path = Path(repo_path) / error["file"]
            
            if not file_path.exists():
                logger.warning(f"File not found: {file_path}")
                return
            
            # Read current content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Apply fix (this is simplified - real implementation would be more sophisticated)
            fixed_content = fix.get("fixed_code", content)
            
            # Write fixed content
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(fixed_content)
            
            logger.info(f"Applied fix to {error['file']}:{error['line']}")
            
        except Exception as e:
            logger.error(f"Failed to apply fix: {e}")
            raise
    
    async def run(self) -> Dict:
        """
        Execute the multi-agent workflow with real-time WebSocket updates.
        
        Returns:
            Dictionary with execution results
        """
        start_time = time.time()
        
        # Initialize state
        initial_state: AgentState = {
            "repository_url": self.repository_url,
            "team_name": self.team_name,
            "team_leader": self.team_leader,
            "repo_path": "",
            "branch_name": self.branch_name,
            "iteration": 1,
            "max_iterations": settings.MAX_ITERATIONS,
            "test_success": False,
            "test_logs": "",
            "errors": [],
            "total_failures": 0,
            "fixes_applied": 0,
            "fixes": [],
            "timeline": [{
                "timestamp": datetime.utcnow().isoformat(),
                "event": "Pipeline started",
                "details": f"Processing {self.repository_url}"
            }],
            "status": "RUNNING",
            "score": 0,
            "execution_time": 0.0,
            "should_retry": True,
            "error_message": ""
        }
        
        try:
            # Send initial update
            await self._send_websocket_update(initial_state, "CLONING")
            
            # Execute workflow with stage tracking
            logger.info("🚀 Starting multi-agent workflow...")
            
            # Clone repository
            current_state = self.repo_agent(initial_state)
            await self._send_websocket_update(current_state, "TEST_DISCOVERY")
            
            # Run tests
            current_state = self.test_agent(current_state)
            await self._send_websocket_update(current_state, "TEST_EXECUTION")
            
            # Main iteration loop
            while current_state["iteration"] <= current_state["max_iterations"]:
                if current_state["test_success"]:
                    break
                
                # Analyze errors
                current_state = self.error_analyzer_agent(current_state)
                await self._send_websocket_update(current_state, "ERROR_ANALYSIS")
                
                # Generate fixes
                current_state = self.fix_agent(current_state)
                await self._send_websocket_update(current_state, "FIX_GENERATION")
                
                # Commit changes
                current_state = self.git_agent(current_state)
                await self._send_websocket_update(current_state, "COMMIT")
                
                # Re-run tests
                current_state = self.test_agent(current_state)
                await self._send_websocket_update(current_state, "CI_MONITOR")
                
                # Increment iteration
                current_state["iteration"] += 1
            
            # Calculate final score
            current_state = self.score_agent(current_state)
            await self._send_websocket_update(current_state, "SCORING")
            
            # Calculate execution time
            execution_time = time.time() - start_time
            current_state["execution_time"] = execution_time
            
            # Send final update
            current_state["status"] = "COMPLETED"
            await self._send_websocket_update(current_state, "COMPLETED")
            
            # Build result
            result = {
                "repository": self.repository_url,
                "branch_created": self.branch_name,
                "team_name": self.team_name,
                "team_leader": self.team_leader,
                "total_failures": current_state["total_failures"],
                "fixes_applied": current_state["fixes_applied"],
                "iterations": current_state["iteration"],
                "status": current_state["status"],
                "score": current_state["score"],
                "execution_time_seconds": execution_time,
                "ci_timeline": current_state["timeline"],
                "fixes": current_state["fixes"]
            }
            
            # Save results
            with open('results.json', 'w') as f:
                json.dump(result, f, indent=2)
            
            logger.info(f"✅ Workflow completed: {current_state['status']}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Workflow failed: {e}")
            # Send error update
            if 'current_state' in locals():
                current_state["status"] = "FAILED"
                current_state["error_message"] = str(e)
                await self._send_websocket_update(current_state, "FAILED")
            raise
        
        finally:
            # Cleanup
            if initial_state.get("repo_path"):
                try:
                    shutil.rmtree(initial_state["repo_path"], ignore_errors=True)
                    logger.info("🧹 Cleaned up temporary directory")
                except Exception as e:
                    logger.warning(f"Failed to cleanup: {e}")
                    shutil.rmtree(initial_state["repo_path"], ignore_errors=True)
                    logger.info("🧹 Cleaned up temporary directory")
                except Exception as e:
                    logger.warning(f"Failed to cleanup: {e}")
