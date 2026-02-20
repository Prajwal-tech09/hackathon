"""
Error Parser Service for parsing test and lint logs
Maps errors to specific categories and extracts structured information
"""
import re
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class ErrorParser:
    """
    Parser for test and lint output logs.
    
    Extracts structured error information and categorizes errors into:
    - LINTING: Code style and quality issues
    - SYNTAX: Syntax errors
    - LOGIC: Runtime logic errors
    - TYPE_ERROR: Type-related errors
    - IMPORT: Import and module errors
    - INDENTATION: Indentation errors
    """
    
    # Error type categories
    ERROR_TYPES = [
        "LINTING",
        "SYNTAX",
        "LOGIC",
        "TYPE_ERROR",
        "IMPORT",
        "INDENTATION"
    ]
    
    def __init__(self):
        """Initialize error parser with pattern definitions"""
        # Patterns for each error type
        self.patterns = {
            "INDENTATION": [
                r"IndentationError",
                r"unexpected indent",
                r"unindent does not match",
                r"expected an indented block",
                r"TabError",
            ],
            "SYNTAX": [
                r"SyntaxError",
                r"invalid syntax",
                r"unexpected token",
                r"unexpected EOF",
                r"ParseError",
                r"unterminated string",
                r"missing \)",
                r"missing \]",
                r"missing }",
            ],
            "IMPORT": [
                r"ImportError",
                r"ModuleNotFoundError",
                r"No module named",
                r"cannot import name",
                r"cannot find module",
                r"Module not found",
            ],
            "TYPE_ERROR": [
                r"TypeError",
                r"type mismatch",
                r"expected .* got",
                r"incompatible types",
                r"mypy.*error",
                r"Argument .* has incompatible type",
            ],
            "LINTING": [
                r"E\d{3}:",  # flake8 error codes
                r"W\d{3}:",  # flake8 warning codes
                r"C\d{3}:",  # flake8 convention codes
                r"F\d{3}:",  # flake8 pyflakes codes
                r"line too long",
                r"trailing whitespace",
                r"unused import",
                r"undefined name",
            ],
            "LOGIC": [
                r"AssertionError",
                r"ValueError",
                r"KeyError",
                r"IndexError",
                r"AttributeError",
                r"ZeroDivisionError",
                r"NameError",
                r"RuntimeError",
                r"FAILED",
                r"test.*failed",
            ],
        }
    
    def parse(self, logs: str) -> List[Dict[str, Any]]:
        """
        Parse logs and extract structured error information.
        
        Args:
            logs: Combined stdout and stderr logs
            
        Returns:
            List of error dictionaries with structure:
            [
                {
                    "file": str,
                    "line": int,
                    "bug_type": str,
                    "message": str
                }
            ]
        """
        if not logs or not logs.strip():
            logger.info("No logs to parse")
            return []
        
        errors = []
        
        # Parse pytest output
        errors.extend(self._parse_pytest(logs))
        
        # Parse flake8 output
        errors.extend(self._parse_flake8(logs))
        
        # Parse mypy output
        errors.extend(self._parse_mypy(logs))
        
        # Parse generic Python errors
        errors.extend(self._parse_python_errors(logs))
        
        # Remove duplicates
        errors = self._deduplicate_errors(errors)
        
        logger.info(f"Parsed {len(errors)} errors from logs")
        return errors
    
    def _parse_pytest(self, logs: str) -> List[Dict[str, Any]]:
        """
        Parse pytest output.
        
        Format examples:
        - test_file.py::test_function FAILED
        - test_file.py:10: AssertionError
        - E       assert 1 == 2
        """
        errors = []
        lines = logs.split('\n')
        
        for i, line in enumerate(lines):
            # Match pytest failure lines
            # Format: path/to/file.py::test_name FAILED
            match = re.search(r'([^\s]+\.py)::(\w+)\s+FAILED', line)
            if match:
                file_path = match.group(1)
                test_name = match.group(2)
                
                # Look ahead for error details
                error_message = self._extract_pytest_error_message(lines, i)
                line_number = self._extract_line_number(error_message)
                bug_type = self._classify_error_type(error_message)
                
                errors.append({
                    "file": file_path,
                    "line": line_number,
                    "bug_type": bug_type,
                    "message": f"Test {test_name} failed: {error_message[:200]}"
                })
            
            # Match pytest error with line number
            # Format: file.py:10: AssertionError
            match = re.search(r'([^\s]+\.py):(\d+):\s*(\w+Error)', line)
            if match:
                errors.append({
                    "file": match.group(1),
                    "line": int(match.group(2)),
                    "bug_type": self._classify_error_type(match.group(3)),
                    "message": line.strip()[:200]
                })
        
        return errors
    
    def _parse_flake8(self, logs: str) -> List[Dict[str, Any]]:
        """
        Parse flake8 output.
        
        Format: file.py:10:5: E501 line too long (82 > 79 characters)
        """
        errors = []
        lines = logs.split('\n')
        
        for line in lines:
            # Match flake8 format: file.py:line:col: CODE message
            match = re.search(r'([^\s:]+\.py):(\d+):(\d+):\s*([A-Z]\d{3})\s+(.+)', line)
            if match:
                file_path = match.group(1)
                line_number = int(match.group(2))
                error_code = match.group(4)
                message = match.group(5)
                
                errors.append({
                    "file": file_path,
                    "line": line_number,
                    "bug_type": "LINTING",
                    "message": f"{error_code}: {message}"[:200]
                })
        
        return errors
    
    def _parse_mypy(self, logs: str) -> List[Dict[str, Any]]:
        """
        Parse mypy output.
        
        Format: file.py:10: error: Incompatible types in assignment
        """
        errors = []
        lines = logs.split('\n')
        
        for line in lines:
            # Match mypy format: file.py:line: error: message
            match = re.search(r'([^\s:]+\.py):(\d+):\s*error:\s*(.+)', line)
            if match:
                errors.append({
                    "file": match.group(1),
                    "line": int(match.group(2)),
                    "bug_type": "TYPE_ERROR",
                    "message": match.group(3).strip()[:200]
                })
        
        return errors
    
    def _parse_python_errors(self, logs: str) -> List[Dict[str, Any]]:
        """
        Parse generic Python traceback errors.
        
        Format:
        File "file.py", line 10, in function_name
            code line
        ErrorType: error message
        """
        errors = []
        lines = logs.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Match Python traceback file line
            match = re.search(r'File "([^"]+)", line (\d+)', line)
            if match:
                file_path = match.group(1)
                line_number = int(match.group(2))
                
                # Look ahead for error type and message
                error_type = None
                error_message = ""
                
                for j in range(i + 1, min(i + 5, len(lines))):
                    error_match = re.search(r'^(\w+Error):\s*(.+)', lines[j])
                    if error_match:
                        error_type = error_match.group(1)
                        error_message = error_match.group(2)
                        break
                
                if error_type:
                    errors.append({
                        "file": file_path,
                        "line": line_number,
                        "bug_type": self._classify_error_type(error_type),
                        "message": f"{error_type}: {error_message}"[:200]
                    })
            
            i += 1
        
        return errors
    
    def _extract_pytest_error_message(self, lines: List[str], start_index: int) -> str:
        """Extract error message from pytest output after FAILED line"""
        message_parts = []
        
        # Look ahead up to 10 lines
        for i in range(start_index + 1, min(start_index + 10, len(lines))):
            line = lines[i]
            
            # Stop at next test or section
            if '::' in line or '=====' in line or '_____' in line:
                break
            
            # Collect error lines
            if line.strip():
                message_parts.append(line.strip())
        
        return ' '.join(message_parts)
    
    def _extract_line_number(self, text: str) -> int:
        """Extract line number from error text"""
        match = re.search(r':(\d+):', text)
        if match:
            return int(match.group(1))
        
        match = re.search(r'line (\d+)', text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        return 0
    
    def _classify_error_type(self, error_text: str) -> str:
        """
        Classify error text into one of the defined error types.
        
        Args:
            error_text: Error message or error type string
            
        Returns:
            One of: LINTING, SYNTAX, LOGIC, TYPE_ERROR, IMPORT, INDENTATION
        """
        error_text_lower = error_text.lower()
        
        # Check each category in priority order
        for error_type, patterns in self.patterns.items():
            for pattern in patterns:
                if re.search(pattern, error_text, re.IGNORECASE):
                    return error_type
        
        # Default to LOGIC for unclassified errors
        return "LOGIC"
    
    def _deduplicate_errors(self, errors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate errors based on file, line, and bug_type"""
        seen = set()
        unique_errors = []
        
        for error in errors:
            key = (error["file"], error["line"], error["bug_type"])
            if key not in seen:
                seen.add(key)
                unique_errors.append(error)
        
        return unique_errors
    
    def get_error_summary(self, errors: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Get summary of errors by type.
        
        Args:
            errors: List of parsed errors
            
        Returns:
            Dictionary with counts per error type
        """
        summary = {error_type: 0 for error_type in self.ERROR_TYPES}
        
        for error in errors:
            bug_type = error.get("bug_type", "LOGIC")
            if bug_type in summary:
                summary[bug_type] += 1
        
        return summary
