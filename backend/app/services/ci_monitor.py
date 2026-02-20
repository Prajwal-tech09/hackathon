from github import Github
from ..config import settings
import time
import logging

logger = logging.getLogger(__name__)

class CIMonitor:
    def __init__(self, repo_url: str):
        self.github = Github(settings.GITHUB_TOKEN)
        self.repo_url = repo_url
        self.repo_name = self._extract_repo_name(repo_url)
    
    def _extract_repo_name(self, url: str) -> str:
        """Extract owner/repo from URL"""
        parts = url.rstrip('/').split('/')
        return f"{parts[-2]}/{parts[-1].replace('.git', '')}"
    
    def check_ci_status(self, branch_name: str, timeout: int = 300) -> str:
        """
        Monitor CI/CD pipeline status
        Returns: 'success', 'failure', 'pending', 'timeout'
        """
        try:
            repo = self.github.get_repo(self.repo_name)
            branch = repo.get_branch(branch_name)
            
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                commit = branch.commit
                statuses = commit.get_combined_status()
                
                if statuses.state == 'success':
                    logger.info(f"CI passed for branch {branch_name}")
                    return 'success'
                elif statuses.state == 'failure':
                    logger.warning(f"CI failed for branch {branch_name}")
                    return 'failure'
                elif statuses.state == 'pending':
                    logger.info(f"CI pending for branch {branch_name}")
                    time.sleep(10)
                else:
                    time.sleep(10)
            
            logger.warning(f"CI check timed out for branch {branch_name}")
            return 'timeout'
            
        except Exception as e:
            logger.error(f"CI monitoring failed: {e}")
            return 'error'
    
    def get_ci_logs(self, branch_name: str) -> list:
        """Get CI/CD logs"""
        try:
            repo = self.github.get_repo(self.repo_name)
            branch = repo.get_branch(branch_name)
            commit = branch.commit
            
            runs = repo.get_workflow_runs(branch=branch_name)
            logs = []
            
            for run in runs:
                logs.append({
                    'name': run.name,
                    'status': run.status,
                    'conclusion': run.conclusion,
                    'url': run.html_url
                })
            
            return logs
        except Exception as e:
            logger.error(f"Failed to get CI logs: {e}")
            return []
