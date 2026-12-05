from typing import Any

from pydantic import BaseModel, Field


class EvidenceRef(BaseModel):
    type: str
    id: str
    quote: str = Field(min_length=1)


class RubricDimensionScore(BaseModel):
    dimension: str
    score: float = Field(ge=1.0, le=5.0)
    rationale: str
    evidence_refs: list[EvidenceRef] = Field(min_length=1)


class GraderRunOutput(BaseModel):
    dimensions: list[RubricDimensionScore]
    summary_md: str


class DeterministicMetrics(BaseModel):
    public_tests_passed: int = 0
    public_tests_total: int = 0
    hidden_tests_passed: int = 0
    hidden_tests_total: int = 0
    hidden_pass_rate: float = 0.0
    terminal_commands_count: int = 0
    code_diffs_count: int = 0
    hints_used: int = 0
    proctoring_flags: int = 0


class EvaluationReport(BaseModel):
    id: str
    session_id: str
    overall_score: float
    recommendation: str
    confidence: float
    needs_human_review: bool
    deterministic_metrics: DeterministicMetrics
    summary_md: str
    rubric_scores: list[dict[str, Any]] = Field(default_factory=list)
