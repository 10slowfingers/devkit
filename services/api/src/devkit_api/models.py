from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

EventSource = Literal["client", "sandbox", "agent", "system"]
InterviewMode = Literal["behavioral", "coding", "system_design", "incident"]
Language = Literal["tr", "en"]
SessionStatus = Literal[
    "provisioning",
    "active",
    "reconnecting",
    "grading",
    "completed",
    "aborted",
]

CLIENT_ALLOWED_TYPES: frozenset[str] = frozenset({"diagram_diff", "activity", "proctoring_flag"})
NON_PERSISTED_TYPES: frozenset[str] = frozenset({"activity"})

ALL_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "code_diff",
        "code_snapshot",
        "test_run",
        "terminal_cmd",
        "diagram_diff",
        "activity",
        "proctoring_flag",
        "transcript",
        "hint_used",
        "session_state",
    }
)


class ScenarioSummary(BaseModel):
    id: str
    version: str
    mode: InterviewMode
    title: dict[str, str]
    languages: list[Language]
    code_languages: list[str] = Field(default_factory=list)
    level: str
    duration_minutes: int
    summary: dict[str, str]


class CreateSessionRequest(BaseModel):
    scenario_version_id: str = Field(min_length=1)
    mode: InterviewMode
    language: Language
    proctoring_level: str = "basic"


class CreateSessionResponse(BaseModel):
    session_id: str
    status: SessionStatus
    livekit_url: str
    livekit_token: str
    gateway_token: str
    gateway_wss_url: str


class SessionStatusResponse(BaseModel):
    session_id: str
    status: SessionStatus
    mode: InterviewMode
    language: Language
    sandbox_ready: bool
    ready_eta_seconds: int
    expires_at: datetime


class IngestEventRequest(BaseModel):
    type: str = Field(min_length=1)
    client_ts_ms: int | None = Field(default=None, ge=0)
    payload: dict[str, Any] = Field(default_factory=dict)


class IngestEventResponse(BaseModel):
    seq: int
    server_ts_ms: int
    persisted: bool


class EndSessionResponse(BaseModel):
    status: SessionStatus
    job_id: str


class SessionRecord(BaseModel):
    id: str
    org_id: str
    scenario_version_id: str
    mode: InterviewMode
    language: Language
    status: SessionStatus
    proctoring_level: str
    sandbox_pod_ref: str | None = None
    livekit_room_name: str
    sandbox_ready: bool = True
    ready_eta_seconds: int = 0
    started_at: datetime
    expires_at: datetime
    ended_at: datetime | None = None
    grading_job_id: str | None = None


class ReportRecord(BaseModel):
    id: str
    session_id: str
    overall_score: float
    recommendation: str | None = None
    confidence: float = 1.0
    needs_human_review: bool = False
    deterministic_metrics: dict[str, Any] = Field(default_factory=dict)
    summary_md: str
    human_override_decision: str | None = None
    rubric_scores: list[dict[str, Any]] = Field(default_factory=list)
    artifacts: list[dict[str, Any]] = Field(default_factory=list)
