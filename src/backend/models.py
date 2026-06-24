from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


class Scenario(BaseModel):
    id: str
    title: str
    background: str
    boss_requests: list[str]


class GameSession(BaseModel):
    session_id: str
    scenario_id: str
    org_template: Literal["speed", "quality"]
    created_at: datetime
    status: Literal["waiting_issue", "processing", "completed", "failed"] = "waiting_issue"
    issue_id: Optional[str] = None
    guild: Optional[str] = None


class IssueSubmission(BaseModel):
    title: str
    body: str


class GameProgress(BaseModel):
    session_id: str
    status: str
    current_step: Optional[str] = None
    minds_active: int = 0
    pr_url: Optional[str] = None


class Score(BaseModel):
    session_id: str
    total_score: int = Field(ge=0, le=100)
    requirement_fit: int = Field(ge=0, le=100)
    speed: int = Field(ge=0, le=100)
    quality: int = Field(ge=0, le=100)
    cost_efficiency: int = Field(ge=0, le=100)
    feedback: str
