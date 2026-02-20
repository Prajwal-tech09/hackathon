"""
Branch naming utility for CI/CD Healing Agent
Generates standardized branch names for automated fixes
"""
import re
from typing import Optional


class BranchNameError(Exception):
    """Custom exception for branch naming errors"""
    pass


def generate_branch_name(team_name: str, team_leader: str) -> str:
    """
    Generate a standardized branch name for automated fixes.
    
    Args:
        team_name: Name of the team
        team_leader: Name of the team leader
        
    Returns:
        Formatted branch name: TEAMNAME_LEADERNAME_AI_Fix
        
    Rules:
        - Convert to uppercase
        - Replace spaces with underscores
        - Remove special characters (keep only A-Z, 0-9, underscore)
        - Format: TEAMNAME_LEADERNAME_AI_Fix
        
    Raises:
        BranchNameError: If inputs are invalid or result in empty branch name
        
    Examples:
        >>> generate_branch_name("Alpha Team", "John Doe")
        'ALPHA_TEAM_JOHN_DOE_AI_Fix'
        
        >>> generate_branch_name("Team-X", "Jane Smith")
        'TEAMX_JANE_SMITH_AI_Fix'
        
        >>> generate_branch_name("DevOps", "Bob")
        'DEVOPS_BOB_AI_Fix'
    """
    # Validate inputs
    _validate_input(team_name, "team_name")
    _validate_input(team_leader, "team_leader")
    
    # Sanitize and format team name
    team_part = _sanitize_name(team_name)
    
    # Sanitize and format team leader name
    leader_part = _sanitize_name(team_leader)
    
    # Validate sanitized parts are not empty
    if not team_part:
        raise BranchNameError(
            f"Team name '{team_name}' resulted in empty string after sanitization"
        )
    
    if not leader_part:
        raise BranchNameError(
            f"Team leader '{team_leader}' resulted in empty string after sanitization"
        )
    
    # Construct branch name
    branch_name = f"{team_part}_{leader_part}_AI_Fix"
    
    # Final validation
    _validate_branch_name(branch_name)
    
    return branch_name


def _validate_input(value: str, field_name: str) -> None:
    """
    Validate input string.
    
    Args:
        value: Input string to validate
        field_name: Name of the field for error messages
        
    Raises:
        BranchNameError: If input is invalid
    """
    if not isinstance(value, str):
        raise BranchNameError(
            f"{field_name} must be a string, got {type(value).__name__}"
        )
    
    if not value or not value.strip():
        raise BranchNameError(f"{field_name} cannot be empty or whitespace only")
    
    if len(value.strip()) > 100:
        raise BranchNameError(
            f"{field_name} is too long (max 100 characters), got {len(value.strip())}"
        )


def _sanitize_name(name: str) -> str:
    """
    Sanitize name by applying formatting rules.
    
    Args:
        name: Input name to sanitize
        
    Returns:
        Sanitized name in uppercase with underscores
        
    Rules:
        1. Convert to uppercase
        2. Remove special characters (keep only A-Z, 0-9, spaces)
        3. Replace spaces with underscores
        4. Remove consecutive underscores
        5. Strip leading/trailing underscores
    """
    # Step 1: Convert to uppercase
    sanitized = name.upper()
    
    # Step 2: Remove special characters (keep only A-Z, 0-9, spaces)
    sanitized = re.sub(r'[^A-Z0-9\s]', '', sanitized)
    
    # Step 3: Replace spaces with underscores
    sanitized = sanitized.replace(' ', '_')
    
    # Step 4: Remove consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Step 5: Strip leading/trailing underscores
    sanitized = sanitized.strip('_')
    
    return sanitized


def _validate_branch_name(branch_name: str) -> None:
    """
    Validate the final branch name.
    
    Args:
        branch_name: Generated branch name to validate
        
    Raises:
        BranchNameError: If branch name is invalid
    """
    # Check if branch name is empty
    if not branch_name:
        raise BranchNameError("Generated branch name is empty")
    
    # Check if branch name ends with _AI_Fix
    if not branch_name.endswith("_AI_Fix"):
        raise BranchNameError(
            f"Branch name must end with '_AI_Fix', got '{branch_name}'"
        )
    
    # Check if branch name contains only valid characters (A-Z, 0-9, underscore)
    # Note: The pattern allows lowercase in the suffix "AI_Fix" but we ensure uppercase elsewhere
    if not re.match(r'^[A-Za-z0-9_]+$', branch_name):
        raise BranchNameError(
            f"Branch name contains invalid characters: '{branch_name}'"
        )
    
    # Check minimum length (at least X_Y_AI_Fix = 10 chars)
    if len(branch_name) < 10:
        raise BranchNameError(
            f"Branch name is too short: '{branch_name}'"
        )
    
    # Check maximum length (Git branch name limit is 255, use 200 as safe limit)
    if len(branch_name) > 200:
        raise BranchNameError(
            f"Branch name is too long ({len(branch_name)} chars, max 200): '{branch_name}'"
        )


# Backward compatibility alias
def create_branch_name(team_name: str, team_leader: str) -> str:
    """
    Alias for generate_branch_name() for backward compatibility.
    
    Deprecated: Use generate_branch_name() instead.
    """
    return generate_branch_name(team_name, team_leader)
