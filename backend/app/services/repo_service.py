import os
import shutil
from git import Repo, GitCommandError
from ..config import settings
from ..utils.project_detector import ProjectDetector
import logging

logger = logging.getLogger(__name__)

class RepoService:
    def __init__(self, repo_url: str, branch_name: str):
        self.repo_url = repo_url
        self.branch_name = branch_name
        self.local_path = f"/tmp/repos/{branch_name}"
        self.repo = None
        self.project_info = None
    
    def clone(self, target_dir: str = None) -> str:
        """
        Clone repository to local path and detect project type.
        
        Args:
            target_dir: Optional target directory (uses default if not provided)
            
        Returns:
            str: Path to cloned repository
        """
        if target_dir:
            self.local_path = target_dir
        
        try:
            if os.path.exists(self.local_path):
                shutil.rmtree(self.local_path)
            
            os.makedirs(os.path.dirname(self.local_path), exist_ok=True)
            
            logger.info(f"Cloning {self.repo_url} to {self.local_path}")
            self.repo = Repo.clone_from(
                self.repo_url,
                self.local_path,
                env={"GIT_TERMINAL_PROMPT": "0"}
            )
            
            # Detect project type after cloning
            self._detect_project_type()
            
            return self.local_path
        except GitCommandError as e:
            logger.error(f"Failed to clone repository: {e}")
            raise Exception(f"Repository clone failed: {str(e)}")
    
    def _detect_project_type(self) -> None:
        """Detect project type after cloning"""
        try:
            detector = ProjectDetector(self.local_path)
            self.project_info = detector.detect()
            
            logger.info(f"Project type detected: {self.project_info['project_type']}")
            logger.info(f"Markers found: {self.project_info['markers_found']}")
        except Exception as e:
            logger.warning(f"Failed to detect project type: {e}")
            self.project_info = {
                "project_type": "unknown",
                "markers_found": [],
                "confidence": "none"
            }
    
    def get_project_info(self) -> dict:
        """
        Get detected project information.
        
        Returns:
            Dict with project_type, markers_found, confidence
        """
        if not self.project_info:
            self._detect_project_type()
        
        return self.project_info
    
    def create_branch(self) -> None:
        """Create and checkout new branch"""
        try:
            if not self.repo:
                raise Exception("Repository not cloned")
            
            self.repo.git.checkout('-b', self.branch_name)
            logger.info(f"Created branch: {self.branch_name}")
        except GitCommandError as e:
            logger.error(f"Failed to create branch: {e}")
            raise Exception(f"Branch creation failed: {str(e)}")
    
    def commit(self, message: str, files: list = None) -> str:
        """Commit changes with [AI-AGENT] prefix"""
        try:
            if not self.repo:
                raise Exception("Repository not cloned")
            
            if files:
                self.repo.index.add(files)
            else:
                self.repo.git.add(A=True)
            
            commit_message = f"[AI-AGENT] {message}"
            commit = self.repo.index.commit(commit_message)
            logger.info(f"Committed: {commit_message}")
            return commit.hexsha
        except GitCommandError as e:
            logger.error(f"Failed to commit: {e}")
            raise Exception(f"Commit failed: {str(e)}")
    
    def push(self) -> None:
        """Push branch to remote"""
        try:
            if not self.repo:
                raise Exception("Repository not cloned")
            
            origin = self.repo.remote(name='origin')
            origin.push(self.branch_name)
            logger.info(f"Pushed branch: {self.branch_name}")
        except GitCommandError as e:
            logger.error(f"Failed to push: {e}")
            raise Exception(f"Push failed: {str(e)}")
    
    def cleanup(self) -> None:
        """Remove local repository"""
        try:
            if os.path.exists(self.local_path):
                shutil.rmtree(self.local_path)
                logger.info(f"Cleaned up: {self.local_path}")
        except Exception as e:
            logger.warning(f"Cleanup failed: {e}")
