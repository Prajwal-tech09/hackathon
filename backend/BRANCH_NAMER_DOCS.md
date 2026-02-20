# ✅ Branch Namer Utility - Complete

## Overview
Utility function for generating standardized Git branch names for automated CI/CD fixes.

**Location**: `backend/app/utils/branch_namer.py`

---

## Main Function

### `generate_branch_name(team_name: str, team_leader: str) -> str`

Generates a standardized branch name following strict formatting rules.

**Parameters**:
- `team_name` (str): Name of the team
- `team_leader` (str): Name of the team leader

**Returns**:
- `str`: Formatted branch name in format `TEAMNAME_LEADERNAME_AI_Fix`

**Raises**:
- `BranchNameError`: If inputs are invalid or result in empty branch name

---

## Formatting Rules

The function applies the following rules in order:

1. **Convert to uppercase**: All characters converted to uppercase
2. **Remove special characters**: Only A-Z, 0-9, and spaces are kept
3. **Replace spaces with underscores**: All spaces become underscores
4. **Remove consecutive underscores**: Multiple underscores collapsed to single
5. **Strip leading/trailing underscores**: Clean start and end
6. **Append suffix**: Add `_AI_Fix` at the end

**Format**: `TEAMNAME_LEADERNAME_AI_Fix`

---

## Usage Examples

### Basic Usage

```python
from app.utils.branch_namer import generate_branch_name

# Simple example
branch = generate_branch_name("Alpha Team", "John Doe")
print(branch)  # Output: ALPHA_TEAM_JOHN_DOE_AI_Fix

# With special characters
branch = generate_branch_name("Team-X", "Jane@Smith")
print(branch)  # Output: TEAMX_JANESMITH_AI_Fix

# Lowercase input
branch = generate_branch_name("backend team", "alice jones")
print(branch)  # Output: BACKEND_TEAM_ALICE_JONES_AI_Fix
```

### Real-World Examples

```python
# RIFT Hackathon
branch = generate_branch_name("RIFT Hackathon Team", "Danush Kumar")
# Output: RIFT_HACKATHON_TEAM_DANUSH_KUMAR_AI_Fix

# DevOps Team
branch = generate_branch_name("DevOps Squad", "Bob Johnson")
# Output: DEVOPS_SQUAD_BOB_JOHNSON_AI_Fix

# Backend Engineers
branch = generate_branch_name("Backend Engineers", "Alice Smith")
# Output: BACKEND_ENGINEERS_ALICE_SMITH_AI_Fix
```

### Error Handling

```python
from app.utils.branch_namer import generate_branch_name, BranchNameError

try:
    branch = generate_branch_name("", "Leader")
except BranchNameError as e:
    print(f"Error: {e}")
    # Output: Error: team_name cannot be empty or whitespace only

try:
    branch = generate_branch_name("!@#$", "Leader")
except BranchNameError as e:
    print(f"Error: {e}")
    # Output: Error: Team name '!@#$' resulted in empty string after sanitization
```

---

## Validation Logic

### Input Validation

The function validates inputs before processing:

1. **Type Check**: Must be strings
2. **Empty Check**: Cannot be empty or whitespace only
3. **Length Check**: Maximum 100 characters per input

### Output Validation

The generated branch name is validated:

1. **Format Check**: Must end with `_AI_Fix`
2. **Character Check**: Only alphanumeric and underscores allowed
3. **Length Check**: Minimum 10 characters, maximum 200 characters
4. **No Empty Parts**: Team and leader parts must not be empty after sanitization

---

## Test Results

All tests passing ✅

### Test Coverage

1. ✅ Basic functionality with various inputs
2. ✅ Special character removal
3. ✅ Validation logic for invalid inputs
4. ✅ Uppercase conversion
5. ✅ Real-world examples
6. ✅ Format validation

### Sample Test Output

```
TEST 1: Basic Functionality
✅ generate_branch_name('Alpha Team', 'John Doe')
   Expected: ALPHA_TEAM_JOHN_DOE_AI_Fix
   Got:      ALPHA_TEAM_JOHN_DOE_AI_Fix

TEST 2: Special Character Removal
✅ generate_branch_name('Team!@#$%', 'Leader&*()')
   Expected: TEAM_LEADER_AI_Fix
   Got:      TEAM_LEADER_AI_Fix

TEST 3: Validation Logic
✅ Empty team name
   Correctly raised: team_name cannot be empty or whitespace only

TEST 4: Uppercase Conversion
✅ generate_branch_name('lowercase', 'team')
   Expected: LOWERCASE_TEAM_AI_Fix
   Got:      LOWERCASE_TEAM_AI_Fix
```

---

## Integration with FastAPI

### Example in main.py

```python
from app.utils.branch_namer import generate_branch_name, BranchNameError

@app.post("/run-agent", response_model=AgentResponse)
async def run_agent(request: AgentRequest):
    try:
        # Generate branch name
        branch_name = generate_branch_name(
            request.team_name,
            request.team_leader
        )
        
        # Use branch_name in pipeline...
        
    except BranchNameError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid branch name: {str(e)}"
        )
```

---

## Character Transformation Examples

| Input | Output | Transformation |
|-------|--------|----------------|
| `Alpha Team` | `ALPHA_TEAM` | Uppercase + space to underscore |
| `Team-X` | `TEAMX` | Remove hyphen |
| `User@123` | `USER123` | Remove @ symbol |
| `___Team___` | `TEAM` | Strip underscores |
| `A  B  C` | `A_B_C` | Multiple spaces to single underscore |
| `Team!@#$%` | `TEAM` | Remove all special chars |

---

## Error Cases

### Invalid Inputs

| Input | Error Message |
|-------|---------------|
| `("", "Leader")` | `team_name cannot be empty or whitespace only` |
| `("Team", "")` | `team_leader cannot be empty or whitespace only` |
| `("   ", "Leader")` | `team_name cannot be empty or whitespace only` |
| `("!@#$", "Leader")` | `Team name '!@#$' resulted in empty string after sanitization` |
| `(123, "Leader")` | `team_name must be a string, got int` |
| `("Team", None)` | `team_leader must be a string, got NoneType` |

---

## Custom Exception

### `BranchNameError`

Custom exception class for branch naming errors.

**Usage**:
```python
from app.utils.branch_namer import BranchNameError

try:
    branch = generate_branch_name(invalid_input)
except BranchNameError as e:
    # Handle branch naming error
    logger.error(f"Branch naming failed: {e}")
```

---

## Backward Compatibility

### `create_branch_name()` (Deprecated)

An alias function is provided for backward compatibility:

```python
from app.utils.branch_namer import create_branch_name

# Old function name (deprecated)
branch = create_branch_name("Team", "Leader")

# New function name (recommended)
branch = generate_branch_name("Team", "Leader")
```

**Note**: Use `generate_branch_name()` for new code.

---

## Implementation Details

### Helper Functions

#### `_validate_input(value: str, field_name: str) -> None`
Validates input parameters before processing.

#### `_sanitize_name(name: str) -> str`
Applies sanitization rules to convert input to valid branch name part.

#### `_validate_branch_name(branch_name: str) -> None`
Validates the final generated branch name.

---

## Git Branch Name Compliance

The generated branch names comply with Git branch naming rules:

✅ No spaces (replaced with underscores)
✅ No special characters that could cause issues
✅ No leading/trailing underscores
✅ No consecutive underscores
✅ Maximum length under Git's 255 character limit (capped at 200)
✅ Minimum length ensures meaningful names

---

## Performance

- **Time Complexity**: O(n) where n is the length of input strings
- **Space Complexity**: O(n) for string operations
- **Typical Execution**: < 1ms for normal inputs

---

## Security Considerations

1. **Input Sanitization**: All special characters removed
2. **Length Limits**: Prevents excessively long branch names
3. **Type Validation**: Ensures only strings are processed
4. **No Code Injection**: Regex patterns are safe and validated

---

## Future Enhancements

Potential improvements for future versions:

- [ ] Support for custom suffixes (e.g., `_AI_Fix_v2`)
- [ ] Configurable character limits
- [ ] Support for team IDs or numeric identifiers
- [ ] Branch name collision detection
- [ ] Integration with Git service for validation

---

## Status: ✅ COMPLETE

Branch namer utility is fully implemented and tested with:
- ✅ All formatting rules applied correctly
- ✅ Comprehensive validation logic
- ✅ Error handling with custom exceptions
- ✅ Backward compatibility maintained
- ✅ No syntax errors or diagnostics
- ✅ All test cases passing
- ✅ Ready for production use

**No other files modified** (as requested)
