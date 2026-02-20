"""
Project Type Detector
Automatically detects project type from repository structure
"""
import os
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class ProjectType:
    """Project type constants"""
    PYTHON = "python"
    NODEJS = "nodejs"
    UNKNOWN = "unknown"


class ProjectDetector:
    """
    Detects project type by scanning repository structure.
    
    Detection Rules:
    - Python: requirements.txt OR pyproject.toml OR setup.py
    - NodeJS: package.json
    """
    
    # File markers for each project type
    PYTHON_MARKERS = [
        "requirements.txt",
        "pyproject.toml",
        "setup.py",
        "setup.cfg",
        "Pipfile",
        "poetry.lock"
    ]
    
    NODEJS_MARKERS = [
        "package.json"
    ]
    
    def __init__(self, repo_path: str):
        """
        Initialize detector.
        
        Args:
            repo_path: Absolute path to repository root
        """
        self.repo_path = Path(repo_path)
        
        if not self.repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")
        
        if not self.repo_path.is_dir():
            raise ValueError(f"Repository path is not a directory: {repo_path}")
    
    def detect(self) -> Dict[str, any]:
        """
        Detect project type and return detailed information.
        
        Returns:
            Dict with:
                - project_type (str): Detected project type
                - markers_found (List[str]): Files that indicated the type
                - confidence (str): Detection confidence (high/low)
        """
        logger.info(f"Detecting project type for: {self.repo_path}")
        
        # Check for Python markers
        python_markers = self._find_markers(self.PYTHON_MARKERS)
        
        # Check for NodeJS markers
        nodejs_markers = self._find_markers(self.NODEJS_MARKERS)
        
        # Determine project type
        if python_markers:
            project_type = ProjectType.PYTHON
            markers_found = python_markers
            confidence = "high" if len(python_markers) > 1 else "medium"
        elif nodejs_markers:
            project_type = ProjectType.NODEJS
            markers_found = nodejs_markers
            confidence = "high"
        else:
            project_type = ProjectType.UNKNOWN
            markers_found = []
            confidence = "none"
        
        result = {
            "project_type": project_type,
            "markers_found": markers_found,
            "confidence": confidence
        }
        
        logger.info(f"Detected project type: {project_type} (confidence: {confidence})")
        logger.info(f"Markers found: {markers_found}")
        
        return result
    
    def _find_markers(self, markers: List[str]) -> List[str]:
        """
        Find which markers exist in the repository root.
        
        Args:
            markers: List of file names to check
            
        Returns:
            List of markers that were found
        """
        found = []
        
        for marker in markers:
            marker_path = self.repo_path / marker
            if marker_path.exists():
                found.append(marker)
                logger.debug(f"Found marker: {marker}")
        
        return found
    
    def get_test_commands(self, project_type: str) -> Dict[str, List[str]]:
        """
        Get appropriate test commands for project type.
        
        Args:
            project_type: Project type (python, nodejs, unknown)
            
        Returns:
            Dict with command lists for: install, test, lint, typecheck
        """
        commands = {
            ProjectType.PYTHON: {
                "install": [
                    "pip install --upgrade pip",
                    "pip install pytest flake8 mypy",
                    "pip install -r requirements.txt || pip install -e . || true"
                ],
                "test": [
                    "pytest -v --tb=short || python -m pytest -v --tb=short || true"
                ],
                "lint": [
                    "flake8 . --count --statistics || true"
                ],
                "typecheck": [
                    "mypy . --ignore-missing-imports || true"
                ]
            },
            ProjectType.NODEJS: {
                "install": [
                    "npm install || yarn install || true"
                ],
                "test": [
                    "npm test || yarn test || true"
                ],
                "lint": [
                    "npm run lint || npx eslint . || true"
                ],
                "typecheck": [
                    "npx tsc --noEmit || true"
                ]
            },
            ProjectType.UNKNOWN: {
                "install": [
                    "echo 'Unknown project type - skipping installation'"
                ],
                "test": [
                    "echo 'Unknown project type - no tests to run'"
                ],
                "lint": [
                    "echo 'Unknown project type - no linting available'"
                ],
                "typecheck": [
                    "echo 'Unknown project type - no type checking available'"
                ]
            }
        }
        
        return commands.get(project_type, commands[ProjectType.UNKNOWN])
    
    def get_docker_image(self, project_type: str) -> str:
        """
        Get appropriate Docker image for project type.
        
        Args:
            project_type: Project type
            
        Returns:
            Docker image name
        """
        images = {
            ProjectType.PYTHON: "python:3.11-slim",
            ProjectType.NODEJS: "node:18-alpine",
            ProjectType.UNKNOWN: "ubuntu:22.04"
        }
        
        return images.get(project_type, images[ProjectType.UNKNOWN])
