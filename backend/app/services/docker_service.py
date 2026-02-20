"""
Docker Service for running tests in isolated containers
Uses docker-py to create and manage containers dynamically
"""
import docker
from docker.errors import DockerException, ContainerError, APIError, ImageNotFound
from typing import Dict, Any, Optional
import logging
import os

from ..config import settings

logger = logging.getLogger(__name__)


class DockerServiceError(Exception):
    """Custom exception for Docker service errors"""
    pass


class DockerService:
    """
    Service for running commands in isolated Docker containers.
    
    Features:
    - Dynamic container creation
    - Repository directory mounting
    - Command execution with any Docker image
    - Stdout/stderr capture
    - Timeout enforcement (120s default)
    - Memory limits
    - No privileged containers (security)
    """
    
    # Default configuration
    DEFAULT_IMAGE = "python:3.11-slim"
    DEFAULT_TIMEOUT = 120  # seconds
    DEFAULT_MEMORY_LIMIT = "512m"  # 512 MB
    WORKING_DIR = "/workspace"
    
    def __init__(self):
        """Initialize Docker client"""
        self.client = None
        try:
            self.client = docker.from_env()
            # Test connection
            self.client.ping()
            logger.info("Docker client initialized successfully")
        except DockerException as e:
            logger.error(f"Failed to initialize Docker client: {e}")
            raise DockerServiceError(f"Docker not available: {e}")
    
    def run_pytest(self, repo_path: str, timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
        """
        Run pytest in Docker container.
        
        Args:
            repo_path: Absolute path to repository directory
            timeout: Command timeout in seconds (default: 120)
            
        Returns:
            Dict with 'success' (bool) and 'logs' (str)
        """
        command = "pytest -v --tb=short"
        return self._run_command(repo_path, command, timeout)
    
    def run_flake8(self, repo_path: str, timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
        """
        Run flake8 linter in Docker container.
        
        Args:
            repo_path: Absolute path to repository directory
            timeout: Command timeout in seconds (default: 120)
            
        Returns:
            Dict with 'success' (bool) and 'logs' (str)
        """
        command = "flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics"
        return self._run_command(repo_path, command, timeout)
    
    def run_mypy(self, repo_path: str, timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
        """
        Run mypy type checker in Docker container.
        
        Args:
            repo_path: Absolute path to repository directory
            timeout: Command timeout in seconds (default: 120)
            
        Returns:
            Dict with 'success' (bool) and 'logs' (str)
        """
        command = "mypy . --ignore-missing-imports"
        return self._run_command(repo_path, command, timeout)
    
    def run_command(
        self,
        repo_path: str,
        command: str,
        timeout: int = DEFAULT_TIMEOUT,
        memory_limit: str = DEFAULT_MEMORY_LIMIT,
        image: str = None
    ) -> Dict[str, Any]:
        """
        Run arbitrary command in Docker container.
        
        Args:
            repo_path: Absolute path to repository directory
            command: Command to execute
            timeout: Command timeout in seconds
            memory_limit: Memory limit (e.g., "512m", "1g")
            image: Docker image to use (defaults to DEFAULT_IMAGE)
            
        Returns:
            Dict with:
                - success (bool): True if command succeeded (exit code 0)
                - logs (str): Combined stdout and stderr
                - exit_code (int): Command exit code
        """
        return self._run_command(
            repo_path=repo_path,
            command=command,
            timeout=timeout,
            memory_limit=memory_limit,
            image=image or self.DEFAULT_IMAGE
        )
    
    def _run_command(
        self, 
        repo_path: str, 
        command: str, 
        timeout: int = DEFAULT_TIMEOUT,
        memory_limit: str = DEFAULT_MEMORY_LIMIT,
        image: str = None
    ) -> Dict[str, Any]:
        """
        Run command in isolated Docker container.
        
        Args:
            repo_path: Absolute path to repository directory
            command: Command to execute
            timeout: Command timeout in seconds
            memory_limit: Memory limit (e.g., "512m", "1g")
            image: Docker image to use
            
        Returns:
            Dict with:
                - success (bool): True if command succeeded (exit code 0)
                - logs (str): Combined stdout and stderr
                - exit_code (int): Command exit code
        """
        if not self.client:
            return {
                "success": False,
                "logs": "Docker client not initialized",
                "exit_code": -1
            }
        
        # Use provided image or default
        docker_image = image or self.DEFAULT_IMAGE
        
        # Validate repo path
        if not os.path.exists(repo_path):
            return {
                "success": False,
                "logs": f"Repository path does not exist: {repo_path}",
                "exit_code": -1
            }
        
        if not os.path.isabs(repo_path):
            return {
                "success": False,
                "logs": f"Repository path must be absolute: {repo_path}",
                "exit_code": -1
            }
        
        container = None
        try:
            logger.info(f"Running command in Docker: {command}")
            logger.info(f"Repository path: {repo_path}")
            logger.info(f"Docker image: {docker_image}")
            logger.info(f"Timeout: {timeout}s, Memory limit: {memory_limit}")
            
            # Create and start container
            container = self.client.containers.run(
                image=docker_image,
                command=["sh", "-c", command],
                volumes={
                    repo_path: {
                        'bind': self.WORKING_DIR,
                        'mode': 'rw'
                    }
                },
                working_dir=self.WORKING_DIR,
                detach=True,
                mem_limit=memory_limit,
                memswap_limit=memory_limit,
                network_mode='none',
                remove=False,
                privileged=False,
                cap_drop=['ALL'],
                security_opt=['no-new-privileges'],
            )
            
            logger.info(f"Container created: {container.id[:12]}")
            
            # Wait for container to finish with timeout
            try:
                result = container.wait(timeout=timeout)
                exit_code = result.get('StatusCode', 1)
                
                # Get logs (stdout + stderr combined)
                logs = container.logs(stdout=True, stderr=True).decode('utf-8', errors='replace')
                
                success = (exit_code == 0)
                
                logger.info(f"Container finished with exit code: {exit_code}")
                
                return {
                    "success": success,
                    "logs": logs,
                    "exit_code": exit_code
                }
                
            except Exception as e:
                # Timeout or other wait error
                logger.error(f"Container execution error: {e}")
                
                # Try to get logs even if timeout occurred
                try:
                    logs = container.logs(stdout=True, stderr=True).decode('utf-8', errors='replace')
                except:
                    logs = f"Failed to retrieve logs. Error: {str(e)}"
                
                return {
                    "success": False,
                    "logs": f"Command timed out after {timeout}s\n\n{logs}",
                    "exit_code": -1
                }
        
        except ImageNotFound:
            error_msg = f"Docker image not found: {docker_image}"
            logger.error(error_msg)
            return {
                "success": False,
                "logs": error_msg,
                "exit_code": -1
            }
        
        except APIError as e:
            error_msg = f"Docker API error: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "logs": error_msg,
                "exit_code": -1
            }
        
        except Exception as e:
            error_msg = f"Unexpected error running Docker container: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "logs": error_msg,
                "exit_code": -1
            }
        
        finally:
            # Clean up container
            if container:
                try:
                    container.stop(timeout=5)
                    container.remove(force=True)
                    logger.info(f"Container cleaned up: {container.id[:12]}")
                except Exception as e:
                    logger.warning(f"Failed to clean up container: {e}")
    
    def is_docker_available(self) -> bool:
        """
        Check if Docker is available and running.
        
        Returns:
            bool: True if Docker is available
        """
        if not self.client:
            return False
        
        try:
            self.client.ping()
            return True
        except Exception:
            return False
    
    def pull_image(self, image: str = DEFAULT_IMAGE) -> bool:
        """
        Pull Docker image if not already present.
        
        Args:
            image: Docker image name
            
        Returns:
            bool: True if image is available
        """
        if not self.client:
            return False
        
        try:
            self.client.images.get(image)
            logger.info(f"Image already present: {image}")
            return True
        except ImageNotFound:
            logger.info(f"Pulling image: {image}")
            try:
                self.client.images.pull(image)
                logger.info(f"Image pulled successfully: {image}")
                return True
            except Exception as e:
                logger.error(f"Failed to pull image: {e}")
                return False
        except Exception as e:
            logger.error(f"Error checking image: {e}")
            return False
