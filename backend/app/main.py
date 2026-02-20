from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime
import logging
import json
import asyncio
from pathlib import Path
from typing import Dict
import os

from .schemas import AgentRequest, AgentResponse, HealthResponse
from .database import get_db, init_db
from .models import Run
from .services.agent_orchestrator import AgentOrchestrator
from .utils.branch_namer import generate_branch_name, BranchNameError

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="CI/CD Healing Agent API",
    description="Autonomous multi-agent pipeline for CI/CD healing",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
active_connections: Dict[int, WebSocket] = {}

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "agent": "online",
        "timestamp": datetime.utcnow()
    }

@app.websocket("/ws/run/{run_id}")
async def websocket_endpoint(websocket: WebSocket, run_id: int):
    """
    WebSocket endpoint for real-time pipeline updates
    
    Connects to a specific run and receives real-time updates
    """
    await websocket.accept()
    active_connections[run_id] = websocket
    logger.info(f"WebSocket connected for run_id: {run_id}")
    
    try:
        # Keep connection alive and listen for messages
        while True:
            try:
                # Wait for messages from client (ping/pong)
                data = await websocket.receive_text()
                logger.debug(f"Received from client: {data}")
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected for run_id: {run_id}")
                break
            except Exception as e:
                logger.error(f"WebSocket error for run_id {run_id}: {e}")
                break
    finally:
        # Clean up connection
        if run_id in active_connections:
            del active_connections[run_id]
        logger.info(f"WebSocket connection closed for run_id: {run_id}")

async def send_websocket_update(run_id: int, update: dict):
    """
    Send update to WebSocket client if connected
    
    Args:
        run_id: Database run ID
        update: Dictionary with update data
    """
    if run_id in active_connections:
        try:
            websocket = active_connections[run_id]
            await websocket.send_json(update)
            logger.debug(f"Sent WebSocket update to run_id {run_id}: {update.get('stage')}")
        except Exception as e:
            logger.error(f"Failed to send WebSocket update to run_id {run_id}: {e}")
            # Remove dead connection
            if run_id in active_connections:
                del active_connections[run_id]

@app.post("/run-agent", response_model=AgentResponse)
async def run_agent(request: AgentRequest, db: Session = Depends(get_db)):
    """
    Main endpoint: Run autonomous CI/CD healing pipeline
    
    Workflow:
    1. Validate input
    2. Generate branch name
    3. Save run to database
    4. Trigger agent orchestrator
    5. Update database with results
    6. Generate results.json
    7. Return structured response
    """
    # Validate repository URL
    if not request.repository_url.startswith("https://github.com/"):
        raise HTTPException(
            status_code=400, 
            detail="Only GitHub repositories are supported"
        )
    
    logger.info(f"Received request for repo: {request.repository_url}")
    logger.info(f"Team: {request.team_name}, Leader: {request.team_leader}")
    
    try:
        # Generate branch name
        try:
            branch_name = generate_branch_name(request.team_name, request.team_leader)
            logger.info(f"Generated branch name: {branch_name}")
        except BranchNameError as e:
            raise HTTPException(status_code=400, detail=f"Invalid branch name: {str(e)}")
        
        # Create database record
        db_run = Run(
            repo_url=request.repository_url,
            branch_name=branch_name,
            status="RUNNING"
        )
        db.add(db_run)
        db.commit()
        db.refresh(db_run)
        
        logger.info(f"Created database record with ID: {db_run.id}")
        
        # Initialize and run agent orchestrator
        try:
            orchestrator = AgentOrchestrator(
                repository_url=request.repository_url,
                team_name=request.team_name,
                team_leader=request.team_leader,
                run_id=db_run.id,
                websocket_callback=send_websocket_update
            )
            
            logger.info("Starting agent orchestrator...")
            result = await orchestrator.run()
            logger.info(f"Agent orchestrator completed with status: {result['status']}")
            
        except Exception as e:
            logger.error(f"Agent orchestrator failed: {e}")
            
            # Update database with failure
            db_run.status = "FAILED"
            db_run.final_score = 0
            db.commit()
            
            raise HTTPException(
                status_code=500,
                detail=f"Pipeline execution failed: {str(e)}"
            )
        
        # Update database with results
        try:
            db_run.iterations = result.get("iterations", 0)
            db_run.final_score = float(result.get("score", 0))
            db_run.status = result.get("status", "COMPLETED")
            db.commit()
            
            logger.info(f"Updated database record: iterations={db_run.iterations}, score={db_run.final_score}")
            
        except Exception as e:
            logger.error(f"Failed to update database: {e}")
            # Continue even if database update fails
        
        # Generate results.json dynamically
        try:
            results_path = Path("results.json")
            with open(results_path, 'w') as f:
                json.dump(result, f, indent=2, default=str)
            logger.info(f"Generated results.json at {results_path.absolute()}")
        except Exception as e:
            logger.warning(f"Failed to write results.json: {e}")
            # Continue even if file write fails
        
        # Build and return structured response
        response = {
            "repository": result.get("repository", request.repository_url),
            "branch_created": result.get("branch_created", branch_name),
            "team_name": result.get("team_name", request.team_name),
            "team_leader": result.get("team_leader", request.team_leader),
            "total_failures": result.get("total_failures", 0),
            "fixes_applied": result.get("fixes_applied", 0),
            "iterations": result.get("iterations", 0),
            "status": result.get("status", "COMPLETED"),
            "score": result.get("score", 0),
            "execution_time_seconds": result.get("execution_time_seconds", 0.0),
            "ci_timeline": result.get("ci_timeline", []),
            "fixes": result.get("fixes", [])
        }
        
        logger.info(f"Request completed successfully: {response['status']}")
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
        
    except Exception as e:
        logger.error(f"Unexpected error in run_agent: {e}", exc_info=True)
        
        # Try to update database with error
        try:
            if 'db_run' in locals():
                db_run.status = "FAILED"
                db_run.final_score = 0
                db.commit()
        except:
            pass
        
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

# Mount static files (frontend build)
# Get the path to the dist directory (frontend build output)
DIST_DIR = Path(__file__).parent.parent.parent / "dist"

if DIST_DIR.exists():
    # Mount static assets (JS, CSS, images, etc.)
    app.mount("/assets", StaticFiles(directory=str(DIST_DIR / "assets")), name="assets")
    
    # Serve index.html for all other routes (SPA fallback)
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve the React frontend for all non-API routes"""
        # If it's an API route, let FastAPI handle it
        if full_path.startswith("api/") or full_path.startswith("ws/"):
            raise HTTPException(status_code=404, detail="Not found")
        
        # Check if it's a static file request
        file_path = DIST_DIR / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        
        # Otherwise, serve index.html (SPA fallback)
        index_path = DIST_DIR / "index.html"
        if index_path.exists():
            return FileResponse(index_path)
        else:
            raise HTTPException(status_code=404, detail="Frontend not built")
    
    logger.info(f"Serving frontend from: {DIST_DIR}")
else:
    logger.warning(f"Frontend dist directory not found at: {DIST_DIR}")
    logger.warning("Run 'npm run build' to build the frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
