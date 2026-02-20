"""
Git Service for managing repository operations
Uses PyGithub for GitHub API and subprocess for git commands
"""
from github import Github, GithubException
from typing import Optional, List
import subprocess
import logging
import os

from ..config import settings

logger = logging.getLogger(__name__)


class GitServiceError(Exception):
    """Custom exception for Git service errors"""
    pass


class GitService:
    """
    Service for Git operations including branch creation, commits, and pushes.
    
    Features:
    - PyGithub for GitHub API operations
    - Subprocess for git commands (add, commit, push)
    - Branch creation (never main)
    - Standardized commit messages with [AI-AGENT] Fix: prefix
    - Safe error handling
    """
    
    COMMIT_PREFIX = "[AI-AGENT] Fix:"
    PROTECTED_BRANCHES = ["main", "master", "develop", "production"]
    
    def __init__(self, repo_url: str, branch_name: str, local_path: Optional[str] = None):
        """
        Initialize Git service.
        
        Args:
            repo_url: GitHub repository URL (https://github.com/owner/repo)
            branch_name: Name of the branch to create/use
            local_path: Local path to repository (optional)
            
        Raises:
            GitServiceError: If GitHub token is not configured
        """
        self.repo_url = repo_url
        self.branch_name = branch_name
        self.local_path = local_path
        
        # Validate branch name
        if branch_name.lower() in self.PROTECTED_BRANCHES:
            raise GitServiceError(
                f"Cannot use protected branch '{branch_name}'. "
                f"Protected branches: {', '.join(self.PROTECTED_BRANCHES)}"
            )
        
        # Initialize GitHub client
        if not settings.GITHUB_TOKEN:
            raise GitServiceError("GITHUB_TOKEN not configured in environment")
        
        try:
            self.github = Github(settings.GITHUB_TOKEN)
            # Test authentication
            self.github.get_user().login
            logger.info("GitHub client initialized successfully")
        except GithubException as e:
            raise GitServiceError(f"Failed to authenticate with GitHub: {e}")
        
        # Parse repository owner and name from URL
        self.owner, self.repo_name = self._parse_repo_url(repo_url)
        self.github_repo = None
    
    def _parse_repo_url(self, repo_url: str) -> tuple:
        """
        Parse GitHub repository URL to extract owner and repo name.
        
        Args:
            repo_url: GitHub repository URL
            
        Returns:
            Tuple of (owner, repo_name)
            
        Raises:
            GitServiceError: If URL format is invalid
        """
        try:
            # Handle both HTTPS and SSH URLs
            if repo_url.startswith("https://github.com/"):
                parts = repo_url.replace("https://github.com/", "").rstrip("/").rstrip(".git")
            elif repo_url.startswith("git@github.com:"):
                parts = repo_url.replace("git@github.com:", "").rstrip("/").rstrip(".git")
            else:
                raise ValueError("Invalid GitHub URL format")
            
            owner, repo_name = parts.split("/")
            return owner, repo_name
        except Exception as e:
            raise GitServiceError(f"Invalid repository URL format: {repo_url}. Error: {e}")
    
    def create_branch(self, base_branch: str = "main") -> bool:
        """
        Create a new branch on GitHub.
        
        Args:
            base_branch: Base branch to create from (default: "main")
            
        Returns:
            bool: True if branch created successfully
            
        Raises:
            GitServiceError: If branch creation fails
        """
        try:
            # Get repository
            if not self.github_repo:
                self.github_repo = self.github.get_repo(f"{self.owner}/{self.repo_name}")
            
            logger.info(f"Creating branch '{self.branch_name}' from '{base_branch}'")
            
            # Get base branch reference
            try:
                base_ref = self.github_repo.get_git_ref(f"heads/{base_branch}")
            except GithubException:
                # Try master if main doesn't exist
                logger.warning(f"Branch '{base_branch}' not found, trying 'master'")
                base_ref = self.github_repo.get_git_ref("heads/master")
            
            base_sha = base_ref.object.sha
            
            # Check if branch already exists
            try:
                existing_ref = self.github_repo.get_git_ref(f"heads/{self.branch_name}")
                logger.info(f"Branch '{self.branch_name}' already exists")
                return True
            except GithubException:
                # Branch doesn't exist, create it
                pass
            
            # Create new branch
            self.github_repo.create_git_ref(
                ref=f"refs/heads/{self.branch_name}",
                sha=base_sha
            )
            
            logger.info(f"Branch '{self.branch_name}' created successfully")
            return True
            
        except GithubException as e:
            error_msg = f"Failed to create branch '{self.branch_name}': {e}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
    
    def git_add(self, files: Optional[List[str]] = None) -> bool:
        """
        Stage files for commit using git add.
        
        Args:
            files: List of file paths to add (None = add all)
            
        Returns:
            bool: True if successful
            
        Raises:
            GitServiceError: If git add fails
        """
        if not self.local_path or not os.path.exists(self.local_path):
            raise GitServiceError(f"Local repository path not set or doesn't exist: {self.local_path}")
        
        try:
            if files:
                # Add specific files
                for file in files:
                    cmd = ["git", "add", file]
                    result = subprocess.run(
                        cmd,
                        cwd=self.local_path,
                        capture_output=True,
                        text=True,
                        check=True
                    )
                    logger.info(f"Added file: {file}")
            else:
                # Add all changes
                cmd = ["git", "add", "."]
                result = subprocess.run(
                    cmd,
                    cwd=self.local_path,
                    capture_output=True,
                    text=True,
                    check=True
                )
                logger.info("Added all changes")
            
            return True
            
        except subprocess.CalledProcessError as e:
            error_msg = f"git add failed: {e.stderr}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during git add: {e}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
    
    def git_commit(self, description: str) -> bool:
        """
        Commit staged changes with [AI-AGENT] Fix: prefix.
        
        Args:
            description: Description of the fix (prefix will be added automatically)
            
        Returns:
            bool: True if successful
            
        Raises:
            GitServiceError: If git commit fails
        """
        if not self.local_path or not os.path.exists(self.local_path):
            raise GitServiceError(f"Local repository path not set or doesn't exist: {self.local_path}")
        
        # Ensure commit message starts with [AI-AGENT] Fix:
        if not description.startswith(self.COMMIT_PREFIX):
            commit_message = f"{self.COMMIT_PREFIX} {description}"
        else:
            commit_message = description
        
        try:
            cmd = ["git", "commit", "-m", commit_message]
            result = subprocess.run(
                cmd,
                cwd=self.local_path,
                capture_output=True,
                text=True,
                check=True
            )
            
            logger.info(f"Committed changes: {commit_message}")
            return True
            
        except subprocess.CalledProcessError as e:
            # Check if there are no changes to commit
            if "nothing to commit" in e.stdout or "nothing to commit" in e.stderr:
                logger.warning("No changes to commit")
                return False
            
            error_msg = f"git commit failed: {e.stderr}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during git commit: {e}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
    
    def git_push(self, force: bool = False) -> bool:
        """
        Push commits to remote branch.
        
        Args:
            force: Whether to force push (default: False)
            
        Returns:
            bool: True if successful
            
        Raises:
            GitServiceError: If git push fails
        """
        if not self.local_path or not os.path.exists(self.local_path):
            raise GitServiceError(f"Local repository path not set or doesn't exist: {self.local_path}")
        
        try:
            # Build push command
            cmd = ["git", "push", "origin", self.branch_name]
            if force:
                cmd.append("--force")
            
            result = subprocess.run(
                cmd,
                cwd=self.local_path,
                capture_output=True,
                text=True,
                check=True
            )
            
            logger.info(f"Pushed changes to branch '{self.branch_name}'")
            return True
            
        except subprocess.CalledProcessError as e:
            error_msg = f"git push failed: {e.stderr}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during git push: {e}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
    
    def commit_and_push(self, description: str, files: Optional[List[str]] = None) -> bool:
        """
        Convenience method to add, commit, and push changes.
        
        Args:
            description: Description of the fix
            files: List of files to add (None = add all)
            
        Returns:
            bool: True if successful
            
        Raises:
            GitServiceError: If any operation fails
        """
        try:
            # Stage files
            self.git_add(files)
            
            # Commit changes
            committed = self.git_commit(description)
            if not committed:
                logger.warning("No changes to commit, skipping push")
                return False
            
            # Push to remote
            self.git_push()
            
            logger.info(f"Successfully committed and pushed: {description}")
            return True
            
        except GitServiceError:
            raise
        except Exception as e:
            error_msg = f"Failed to commit and push: {e}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
    
    def get_current_branch(self) -> str:
        """
        Get the current branch name.
        
        Returns:
            str: Current branch name
            
        Raises:
            GitServiceError: If unable to get branch name
        """
        if not self.local_path or not os.path.exists(self.local_path):
            raise GitServiceError(f"Local repository path not set or doesn't exist: {self.local_path}")
        
        try:
            cmd = ["git", "rev-parse", "--abbrev-ref", "HEAD"]
            result = subprocess.run(
                cmd,
                cwd=self.local_path,
                capture_output=True,
                text=True,
                check=True
            )
            
            branch = result.stdout.strip()
            return branch
            
        except subprocess.CalledProcessError as e:
            error_msg = f"Failed to get current branch: {e.stderr}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
    
    def checkout_branch(self, create_if_missing: bool = True) -> bool:
        """
        Checkout the specified branch.
        
        Args:
            create_if_missing: Create branch if it doesn't exist locally
            
        Returns:
            bool: True if successful
            
        Raises:
            GitServiceError: If checkout fails
        """
        if not self.local_path or not os.path.exists(self.local_path):
            raise GitServiceError(f"Local repository path not set or doesn't exist: {self.local_path}")
        
        try:
            # Try to checkout existing branch
            cmd = ["git", "checkout", self.branch_name]
            result = subprocess.run(
                cmd,
                cwd=self.local_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info(f"Checked out branch '{self.branch_name}'")
                return True
            
            # Branch doesn't exist locally
            if create_if_missing:
                # Create and checkout new branch
                cmd = ["git", "checkout", "-b", self.branch_name]
                result = subprocess.run(
                    cmd,
                    cwd=self.local_path,
                    capture_output=True,
                    text=True,
                    check=True
                )
                logger.info(f"Created and checked out branch '{self.branch_name}'")
                return True
            else:
                raise GitServiceError(f"Branch '{self.branch_name}' does not exist")
            
        except subprocess.CalledProcessError as e:
            error_msg = f"Failed to checkout branch '{self.branch_name}': {e.stderr}"
            logger.error(error_msg)
            raise GitServiceError(error_msg)
    
    def set_local_path(self, path: str) -> None:
        """
        Set the local repository path.
        
        Args:
            path: Absolute path to local repository
        """
        if not os.path.isabs(path):
            raise GitServiceError(f"Path must be absolute: {path}")
        
        self.local_path = path
        logger.info(f"Local repository path set to: {path}")
