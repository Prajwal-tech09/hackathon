"""
Test Runner with Automatic Project Type Detection
Supports Python and NodeJS projects
"""
import os
import logging
from typing import Dict, List, Tuple
from .docker_service import DockerService
from ..utils.project_detector import ProjectDetector, ProjectType

logger = logging.getLogger(__name__)


class TestRunner:
    """
    Automatically detects project type and runs appropriate tests.
    
    Supported Project Types:
    - Python: pytest, flake8, mypy
    - NodeJS: npm test, eslint, tsc
    """
    
    def __init__(self, repo_path: str):
        """
        Initialize test runner with automatic project detection.
        
        Args:
            repo_path: Absolute path to repository root
        """
        self.repo_path = repo_path
        self.docker = DockerService()
        
        # Detect project type
        detector = ProjectDetector(repo_path)
        self.project_info = detector.detect()
        self.project_type = self.project_info['project_type']
        
        # Get appropriate commands and Docker image
        self.commands = detector.get_test_commands(self.project_type)
        self.docker_image = detector.get_docker_image(self.project_type)
        
        logger.info(f"Test runner initialized for {self.project_type} project")
        logger.info(f"Docker image: {self.docker_image}")
    
    def get_project_info(self) -> Dict:
        """
        Get detected project information.
        
        Returns:
            Dict with project_type, markers_found, confidence
        """
        return self.project_info
    
    def install_dependencies(self) -> Dict[str, any]:
        """
        Install project dependencies based on detected project type.
        
        Returns:
            Dict with success, logs, exit_code
        """
        logger.info(f"Installing dependencies for {self.project_type} project")
        
        # Combine all install commands
        install_commands = " && ".join(self.commands['install'])
        
        result = self.docker.run_command(
            repo_path=self.repo_path,
            command=install_commands,
            timeout=300,  # 5 minutes for installation
            image=self.docker_image
        )
        
        logger.info(f"Dependency installation {'succeeded' if result['success'] else 'failed'}")
        return result
    
    def run_tests(self) -> Dict[str, any]:
        """
        Run all tests based on detected project type.
        
        Returns:
            Dict with success, logs, exit_code
        """
        logger.info(f"Running tests for {self.project_type} project")
        
        # Combine all test commands
        test_commands = " && ".join(self.commands['test'])
        
        result = self.docker.run_command(
            repo_path=self.repo_path,
            command=test_commands,
            timeout=300,  # 5 minutes for tests
            image=self.docker_image
        )
        
        logger.info(f"Tests {'passed' if result['success'] else 'failed'}")
        return result
    
    def run_linters(self) -> Dict[str, any]:
        """
        Run linting tools based on detected project type.
        
        Returns:
            Dict with success, logs, exit_code
        """
        logger.info(f"Running linters for {self.project_type} project")
        
        # Combine all lint commands
        lint_commands = " && ".join(self.commands['lint'])
        
        result = self.docker.run_command(
            repo_path=self.repo_path,
            command=lint_commands,
            timeout=180,  # 3 minutes for linting
            image=self.docker_image
        )
        
        logger.info(f"Linting {'passed' if result['success'] else 'failed'}")
        return result
    
    def run_type_check(self) -> Dict[str, any]:
        """
        Run type checking based on detected project type.
        
        Returns:
            Dict with success, logs, exit_code
        """
        logger.info(f"Running type check for {self.project_type} project")
        
        # Combine all typecheck commands
        typecheck_commands = " && ".join(self.commands['typecheck'])
        
        result = self.docker.run_command(
            repo_path=self.repo_path,
            command=typecheck_commands,
            timeout=180,  # 3 minutes for type checking
            image=self.docker_image
        )
        
        logger.info(f"Type checking {'passed' if result['success'] else 'failed'}")
        return result
    
    def run_all(self) -> Dict[str, any]:
        """
        Run complete test suite: install, test, lint, typecheck.
        
        Returns:
            Dict with:
                - project_type: Detected project type
                - project_info: Full project detection info
                - install: Installation results
                - tests: Test results
                - lint: Linting results
                - typecheck: Type checking results
                - overall_success: True if all passed
        """
        logger.info(f"Running complete test suite for {self.project_type} project")
        
        results = {
            "project_type": self.project_type,
            "project_info": self.project_info,
            "install": None,
            "tests": None,
            "lint": None,
            "typecheck": None,
            "overall_success": False
        }
        
        # Install dependencies
        results['install'] = self.install_dependencies()
        if not results['install']['success']:
            logger.warning("Dependency installation failed, continuing anyway...")
        
        # Run tests
        results['tests'] = self.run_tests()
        
        # Run linters
        results['lint'] = self.run_linters()
        
        # Run type checking
        results['typecheck'] = self.run_type_check()
        
        # Determine overall success
        # Tests must pass, lint and typecheck are warnings
        results['overall_success'] = results['tests']['success']
        
        logger.info(f"Test suite completed. Overall success: {results['overall_success']}")
        
        return results
