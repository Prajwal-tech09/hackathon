from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Request Schemas
class AgentRequest(BaseModel):
    repository_url: str = Field(..., description="GitHub repository URL")
    team_name: str = Field(..., description="Team name")
    team_leader: str = Field(..., description="Team leader name")

# Database Schemas
class RunCreate(BaseModel):
    """Schema for creating a new run in database"""
    repo_url: str
    branch_name: str
    iterations: int = 0
    final_score: float = 0.0
    status: str = "PENDING"

class RunResponse(BaseModel):
    """Schema for run response from database"""
    id: int
    repo_url: str
    branch_name: str
    iterations: int
    final_score: float
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Response Schemas
class TimelineEvent(BaseModel):
    timestamp: datetime
    event: str
    details: str

class Fix(BaseModel):
    iteration: int
    bug_type: str
    file: str
    line: int
    description: str
    fix: str
    status: str

class AgentResponse(BaseModel):
    repository: str
    branch_created: str
    team_name: str
    team_leader: str
    total_failures: int
    fixes_applied: int
    iterations: int
    status: str
    score: int
    execution_time_seconds: float
    ci_timeline: List[TimelineEvent]
    fixes: Optional[List[Fix]] = []

class HealthResponse(BaseModel):
    status: str
    agent: str
    timestamp: datetime
