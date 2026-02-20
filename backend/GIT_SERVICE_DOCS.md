# ✅ Git Service Implementation - Complete

## Overview
Production-ready Git service for managing repository operations using PyGithub and subprocess.

**Location**: `backend/app/services/git_service.py`

---

## Features Implemented

### ✅ Core Functionality
- **PyGithub integration**: GitHub API operations with token authentication
- **Branch creation**: Create branches via GitHub API (never main/master)
- **Git operations**: add, commit, push using subprocess
- **Commit message prefix**: Automatic `[AI-AGENT] Fix:` prefix
- **Protected branches**: Prevents operations on main, master, develop, production
- **Safe error handling**: Comprehensive exception handling and logging

### ✅ Security Features
- Token-based authentication from environment variable
- Protected branch validation
- Safe subprocess execution
- Error logging without exposing sensitive data

---

## Class: `GitService`

### Configuration Constants

```python
COMMIT_PREFIX = "[AI-AGENT] Fix:"
PROTECTED_BRANCHES = ["main", "master", "develop", "production"]
```

---

## Methods

### `__init__(repo_url, branch_name, local_path=None)`

Initialize Git service with repository details.

**Parameters**:
- `repo_url` (str): GitHub repository URL (https://github.com/owner/repo)
- `branch_name` (str): Name of the branch to create/use
- `local_path` (str, optional): Local path to repository

**Raises**:
- `GitServiceError`: If GitHub token not configured or branch is protected

**Example**:
```python
from app.services.git_service import GitService, GitServiceError

try:
    service = GitService(
        repo_url="https://github.com/user/repo",
        branch_name="TEAM_LEADER_AI_Fix",
        local_path="/path/to/repo"
    )
except GitServiceError as e:
    print(f"Error: {e}")
```

---

### `create_branch(base_branch="main") -> bool`

Create a new branch on GitHub using PyGithub.

**Parameters**:
- `base_branch` (str): Base branch to create from (default: "main")

**Returns**:
- `bool`: True if branch created successfully

**Raises**:
- `GitServiceError`: If branch creation fails

**Example**:
```python
service = GitService(
    repo_url="https://github.com/user/repo",
    branch_name="FEATURE_BRANCH_AI_Fix"
)

# Create branch from main
service.create_branch()

# Create branch from develop
service.create_branch(base_branch="develop")
```

**Notes**:
- Uses GitHub API (PyGithub)
- Automatically falls back to "master" if "main" doesn't exist
- Returns True if branch already exists
- Never creates protected branches

---

### `git_add(files=None) -> bool`

Stage files for commit using subprocess.

**Parameters**:
- `files` (List[str], optional): List of file paths to add (None = add all)

**Returns**:
- `bool`: True if successful

**Raises**:
- `GitServiceError`: If git add fails

**Example**:
```python
# Add all changes
service.git_add()

# Add specific files
service.git_add(["file1.py", "file2.py"])
```

**Command executed**:
```bash
# Add all
git add .

# Add specific files
git add file1.py
git add file2.py
```

---

### `git_commit(description) -> bool`

Commit staged changes with `[AI-AGENT] Fix:` prefix.

**Parameters**:
- `description` (str): Description of the fix (prefix added automatically)

**Returns**:
- `bool`: True if successful, False if nothing to commit

**Raises**:
- `GitServiceError`: If git commit fails

**Example**:
```python
# Prefix will be added automatically
service.git_commit("Fixed linting errors in main.py")
# Commits as: "[AI-AGENT] Fix: Fixed linting errors in main.py"

# Prefix already present (won't duplicate)
service.git_commit("[AI-AGENT] Fix: Fixed type errors")
# Commits as: "[AI-AGENT] Fix: Fixed type errors"
```

**Command executed**:
```bash
git commit -m "[AI-AGENT] Fix: <description>"
```

---

### `git_push(force=False) -> bool`

Push commits to remote branch using subprocess.

**Parameters**:
- `force` (bool): Whether to force push (default: False)

**Returns**:
- `bool`: True if successful

**Raises**:
- `GitServiceError`: If git push fails

**Example**:
```python
# Normal push
service.git_push()

# Force push (use with caution)
service.git_push(force=True)
```

**Command executed**:
```bash
# Normal push
git push origin <branch_name>

# Force push
git push origin <branch_name> --force
```

---

### `commit_and_push(description, files=None) -> bool`

Convenience method to add, commit, and push in one call.

**Parameters**:
- `description` (str): Description of the fix
- `files` (List[str], optional): List of files to add (None = add all)

**Returns**:
- `bool`: True if successful

**Raises**:
- `GitServiceError`: If any operation fails

**Example**:
```python
# Add all, commit, and push
service.commit_and_push("Fixed all linting errors")

# Add specific files, commit, and push
service.commit_and_push(
    "Fixed type errors",
    files=["module1.py", "module2.py"]
)
```

---

### `get_current_branch() -> str`

Get the current branch name.

**Returns**:
- `str`: Current branch name

**Raises**:
- `GitServiceError`: If unable to get branch name

**Example**:
```python
current = service.get_current_branch()
print(f"Current branch: {current}")
```

**Command executed**:
```bash
git rev-parse --abbrev-ref HEAD
```

---

### `checkout_branch(create_if_missing=True) -> bool`

Checkout the specified branch.

**Parameters**:
- `create_if_missing` (bool): Create branch if it doesn't exist locally

**Returns**:
- `bool`: True if successful

**Raises**:
- `GitServiceError`: If checkout fails

**Example**:
```python
# Checkout existing branch or create if missing
service.checkout_branch()

# Only checkout if exists (don't create)
service.checkout_branch(create_if_missing=False)
```

**Command executed**:
```bash
# Checkout existing
git checkout <branch_name>

# Create and checkout
git checkout -b <branch_name>
```

---

### `set_local_path(path) -> None`

Set the local repository path.

**Parameters**:
- `path` (str): Absolute path to local repository

**Raises**:
- `GitServiceError`: If path is not absolute

**Example**:
```python
service.set_local_path("/absolute/path/to/repo")
```

---

## Usage Examples

### Complete Workflow

```python
from app.services.git_service import GitService, GitServiceError

try:
    # Initialize service
    service = GitService(
        repo_url="https://github.com/user/repo",
        branch_name="TEAM_LEADER_AI_Fix"
    )
    
    # Create branch on GitHub
    service.create_branch()
    
    # Set local repository path
    service.set_local_path("/path/to/cloned/repo")
    
    # Checkout the branch locally
    service.checkout_branch()
    
    # Make changes to files...
    
    # Commit and push changes
    service.commit_and_push("Fixed linting errors in main module")
    
    print("✅ Changes committed and pushed successfully!")
    
except GitServiceError as e:
    print(f"❌ Git operation failed: {e}")
```

### Step-by-Step Operations

```python
service = GitService(
    repo_url="https://github.com/user/repo",
    branch_name="FIX_BRANCH_AI_Fix",
    local_path="/path/to/repo"
)

# Create branch on GitHub
service.create_branch()

# Checkout branch locally
service.checkout_branch()

# Stage specific files
service.git_add(["file1.py", "file2.py"])

# Commit with automatic prefix
service.git_commit("Fixed type errors in authentication module")

# Push to remote
service.git_push()
```

### Error Handling

```python
from app.services.git_service import GitServiceError

try:
    service = GitService(
        repo_url="https://github.com/user/repo",
        branch_name="main"  # Protected branch!
    )
except GitServiceError as e:
    print(f"Cannot use protected branch: {e}")

try:
    service = GitService(
        repo_url="https://github.com/user/repo",
        branch_name="FEATURE_AI_Fix"
    )
    service.git_commit("Fixed bugs")
except GitServiceError as e:
    print(f"Commit failed: {e}")
```

---

## Protected Branches

The following branches are protected and cannot be used:

- `main`
- `master`
- `develop`
- `production`

Attempting to use these branches will raise a `GitServiceError`.

**Example**:
```python
# This will raise GitServiceError
service = GitService(
    repo_url="https://github.com/user/repo",
    branch_name="main"
)
# Error: Cannot use protected branch 'main'
```

---

## Commit Message Format

All commits automatically use the `[AI-AGENT] Fix:` prefix.

**Examples**:

| Input | Actual Commit Message |
|-------|----------------------|
| `"Fixed linting errors"` | `[AI-AGENT] Fix: Fixed linting errors` |
| `"Resolved type issues"` | `[AI-AGENT] Fix: Resolved type issues` |
| `"[AI-AGENT] Fix: Already prefixed"` | `[AI-AGENT] Fix: Already prefixed` |

---

## Environment Configuration

### Required Environment Variable

```bash
# backend/.env
GITHUB_TOKEN=ghp_your_github_personal_access_token
```

### Creating a GitHub Token

1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Select scopes:
   - `repo` (Full control of private repositories)
   - `workflow` (Update GitHub Action workflows)
4. Copy token and add to `.env` file

---

## Error Handling

### GitServiceError

Custom exception for all Git service errors.

```python
try:
    service.git_push()
except GitServiceError as e:
    logger.error(f"Push failed: {e}")
```

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `GITHUB_TOKEN not configured` | Token missing from environment | Add token to `.env` file |
| `Cannot use protected branch` | Trying to use main/master | Use a feature branch name |
| `Failed to authenticate with GitHub` | Invalid token | Check token permissions |
| `git add failed` | Invalid file path | Verify file exists |
| `git commit failed` | No changes to commit | Make changes before committing |
| `git push failed` | Network or permission issue | Check network and repository access |
| `Local repository path not set` | Path not configured | Call `set_local_path()` first |

---

## Subprocess Commands

All git operations use subprocess for security and reliability:

### git add
```python
subprocess.run(
    ["git", "add", "."],
    cwd=local_path,
    capture_output=True,
    text=True,
    check=True
)
```

### git commit
```python
subprocess.run(
    ["git", "commit", "-m", commit_message],
    cwd=local_path,
    capture_output=True,
    text=True,
    check=True
)
```

### git push
```python
subprocess.run(
    ["git", "push", "origin", branch_name],
    cwd=local_path,
    capture_output=True,
    text=True,
    check=True
)
```

---

## Integration with Agent Orchestrator

### Example Integration

```python
from app.services.git_service import GitService
from app.services.docker_service import DockerService
from app.utils.branch_namer import generate_branch_name

class AgentOrchestrator:
    def __init__(self, repo_url: str, team_name: str, team_leader: str):
        # Generate branch name
        branch_name = generate_branch_name(team_name, team_leader)
        
        # Initialize services
        self.git_service = GitService(repo_url, branch_name)
        self.docker_service = DockerService()
    
    async def run_pipeline(self, repo_path: str):
        # Create branch on GitHub
        self.git_service.create_branch()
        
        # Set local path
        self.git_service.set_local_path(repo_path)
        
        # Checkout branch
        self.git_service.checkout_branch()
        
        # Run tests
        result = self.docker_service.run_pytest(repo_path)
        
        if not result["success"]:
            # Apply fixes...
            
            # Commit and push fixes
            self.git_service.commit_and_push(
                "Fixed test failures in authentication module"
            )
```

---

## Dependencies

```python
# requirements.txt
PyGithub==2.8.1
GitPython==3.1.46
```

Install with:
```bash
pip install PyGithub GitPython
```

---

## Testing

### Requirements

- GitHub token configured in `.env`
- Git installed and configured
- Valid GitHub repository access

### Test Script

```python
from app.services.git_service import GitService

# Initialize
service = GitService(
    repo_url="https://github.com/user/repo",
    branch_name="TEST_BRANCH_AI_Fix",
    local_path="/path/to/repo"
)

# Create branch
service.create_branch()

# Checkout branch
service.checkout_branch()

# Make changes...

# Commit and push
service.commit_and_push("Test commit")
```

---

## Status: ✅ COMPLETE

Git service is fully implemented with:
- ✅ PyGithub for GitHub API operations
- ✅ Token authentication from environment variable
- ✅ Branch creation (never main/master/develop/production)
- ✅ Subprocess for git add, commit, push
- ✅ Automatic `[AI-AGENT] Fix:` commit prefix
- ✅ Safe error handling with GitServiceError
- ✅ Comprehensive logging
- ✅ Protected branch validation
- ✅ No other files modified

**Ready for production use** (requires GitHub token and git installation)
