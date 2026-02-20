# 📡 API Documentation - CI/CD Healing Agent

## Base URL
```
Development: http://localhost:8000
Production: https://your-domain.com/api
```

## Authentication
Currently no authentication required for hackathon demo.
For production, implement JWT tokens or API keys.

---

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the API is running and healthy.

**Response:**
```json
{
  "status": "ok",
  "agent": "online",
  "timestamp": "2026-02-19T23:45:12.123456"
}
```

**Status Codes:**
- `200 OK`: Service is healthy
- `503 Service Unavailable`: Service is down

**Example:**
```bash
curl http://localhost:8000/health
```

---

### 2. Run Healing Agent

**POST** `/run-agent`

Start the autonomous CI/CD healing pipeline for a GitHub repository.

**Request Body:**
```json
{
  "repo_url": "https://github.com/username/repository",
  "team_name": "TeamAlpha",
  "leader_name": "JohnDoe"
}
```

**Request Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `repo_url` | string | Yes | Full GitHub repository URL (must start with `https://github.com/`) |
| `team_name` | string | Yes | Team name (used in branch name) |
| `leader_name` | string | Yes | Team leader name (used in branch name) |

**Response:**
```json
{
  "repo_url": "https://github.com/username/repository",
  "branch_name": "TEAMALPHA_JOHNDOE_AI_Fix",
  "team_name": "TeamAlpha",
  "leader_name": "JohnDoe",
  "total_failures": 5,
  "total_fixes": 5,
  "iterations_used": 3,
  "ci_status": "passing",
  "time_taken": "6m 45s",
  "score": {
    "base": 100,
    "speed_bonus": 0,
    "efficiency_penalty": 10,
    "final_score": 90
  },
  "fixes": [
    {
      "iteration": 1,
      "bug_type": "import_error",
      "file": "src/utils.js",
      "line": 12,
      "description": "Missing import statement for 'lodash'",
      "fix": "import _ from 'lodash';",
      "status": "applied"
    },
    {
      "iteration": 1,
      "bug_type": "syntax_error",
      "file": "src/components/Button.tsx",
      "line": 45,
      "description": "Missing closing bracket",
      "fix": "Added '}' at line 45",
      "status": "applied"
    },
    {
      "iteration": 2,
      "bug_type": "type_error",
      "file": "src/types/index.ts",
      "line": 8,
      "description": "Type mismatch in function parameter",
      "fix": "Changed parameter type from 'string' to 'number'",
      "status": "applied"
    }
  ],
  "timeline": [
    {
      "timestamp": "2026-02-19T23:45:12Z",
      "event": "Pipeline started",
      "details": "Cloning repository..."
    },
    {
      "timestamp": "2026-02-19T23:45:18Z",
      "event": "Repository cloned",
      "details": "Successfully cloned to sandbox"
    },
    {
      "timestamp": "2026-02-19T23:45:25Z",
      "event": "Dependencies installed",
      "details": "npm install completed"
    },
    {
      "timestamp": "2026-02-19T23:45:32Z",
      "event": "Tests executed",
      "details": "5 failures detected"
    },
    {
      "timestamp": "2026-02-19T23:46:15Z",
      "event": "Fixes generated",
      "details": "3 fixes created by AI"
    },
    {
      "timestamp": "2026-02-19T23:46:22Z",
      "event": "Fixes applied",
      "details": "All fixes applied successfully"
    },
    {
      "timestamp": "2026-02-19T23:46:30Z",
      "event": "Tests re-executed",
      "details": "2 failures remaining"
    },
    {
      "timestamp": "2026-02-19T23:47:10Z",
      "event": "Iteration 2 completed",
      "details": "2 additional fixes applied"
    },
    {
      "timestamp": "2026-02-19T23:47:45Z",
      "event": "All tests passing",
      "details": "CI/CD pipeline successful"
    },
    {
      "timestamp": "2026-02-19T23:47:57Z",
      "event": "Changes pushed",
      "details": "Pushed to branch TEAMALPHA_JOHNDOE_AI_Fix"
    },
    {
      "timestamp": "2026-02-19T23:48:00Z",
      "event": "Pipeline completed",
      "details": "Total time: 6m 45s"
    }
  ]
}
```

**Status Codes:**
- `200 OK`: Pipeline completed successfully
- `400 Bad Request`: Invalid input (e.g., invalid repo URL)
- `500 Internal Server Error`: Pipeline failed

**Error Response:**
```json
{
  "detail": "Agent pipeline failed: Repository not found"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/run-agent \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/username/repository",
    "team_name": "TeamAlpha",
    "leader_name": "JohnDoe"
  }'
```

---

### 3. Get Results

**GET** `/results`

Retrieve the latest pipeline execution results.

**Response:**
```json
{
  "repo_url": "https://github.com/username/repository",
  "branch_name": "TEAMALPHA_JOHNDOE_AI_Fix",
  "team_name": "TeamAlpha",
  "leader_name": "JohnDoe",
  "total_failures": 5,
  "total_fixes": 5,
  "iterations_used": 3,
  "ci_status": "passing",
  "time_taken": "6m 45s",
  "score": {
    "base": 100,
    "speed_bonus": 0,
    "efficiency_penalty": 10,
    "final_score": 90
  },
  "fixes": [...],
  "timeline": [...]
}
```

**Status Codes:**
- `200 OK`: Results found
- `404 Not Found`: No results available yet

**Example:**
```bash
curl http://localhost:8000/results
```

---

## Data Models

### AgentRequest
```typescript
interface AgentRequest {
  repo_url: string;      // GitHub repository URL
  team_name: string;     // Team name
  leader_name: string;   // Team leader name
}
```

### AgentResponse
```typescript
interface AgentResponse {
  repo_url: string;
  branch_name: string;
  team_name: string;
  leader_name: string;
  total_failures: number;
  total_fixes: number;
  iterations_used: number;
  ci_status: "passing" | "failing" | "pending";
  time_taken: string;
  score: Score;
  fixes: Fix[];
  timeline: TimelineEvent[];
}
```

### Score
```typescript
interface Score {
  base: number;              // Base score (100 if passing)
  speed_bonus: number;       // +20 if completed in <5 min
  efficiency_penalty: number; // -10 per iteration beyond 2
  final_score: number;       // Total score (0-120)
}
```

### Fix
```typescript
interface Fix {
  iteration: number;         // Which iteration this fix was applied
  bug_type: BugType;        // Type of bug fixed
  file: string;             // File path
  line: number;             // Line number
  description: string;      // Human-readable description
  fix: string;              // The actual fix applied
  status: "applied" | "failed" | "skipped";
}
```

### BugType
```typescript
type BugType = 
  | "syntax_error"
  | "import_error"
  | "type_error"
  | "logic_error"
  | "linting_error"
  | "indentation_error"
  | "missing_dependency"
  | "configuration_error";
```

### TimelineEvent
```typescript
interface TimelineEvent {
  timestamp: string;        // ISO 8601 time