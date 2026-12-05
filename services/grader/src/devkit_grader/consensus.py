from collections import defaultdict
from dataclasses import dataclass
from typing import Any

from devkit_grader.models import GraderRunOutput


@dataclass(frozen=True)
class ConsensusResult:
    overall_score: float
    recommendation: str
    confidence: float
    needs_human_review: bool
    dimension_scores: list[dict[str, Any]]
    summary_md: str


def calibrate_recommendation(score: float) -> str:
    if score >= 4.5:
        return "strong_hire"
    if score >= 3.75:
        return "hire"
    if score >= 3.2:
        return "lean_hire"
    if score >= 2.4:
        return "lean_no_hire"
    return "no_hire"


def _weighted_run_score(run: GraderRunOutput, weights: dict[str, float]) -> float:
    total_weight = 0.0
    weighted_sum = 0.0
    for dim in run.dimensions:
        w = weights.get(dim.dimension, 1.0 / max(len(run.dimensions), 1))
        weighted_sum += dim.score * w
        total_weight += w
    if total_weight == 0:
        return 0.0
    return weighted_sum / total_weight


def aggregate_consensus(
    runs: list[GraderRunOutput],
    weights: dict[str, float],
    *,
    confidence_threshold: float = 0.75,
) -> ConsensusResult:
    """Aggregate N=3 independent grader runs into calibrated score + confidence."""
    if not runs:
        raise ValueError("At least one grader run is required")

    run_totals = [_weighted_run_score(r, weights) for r in runs]
    overall = round(sum(run_totals) / len(run_totals), 2)
    spread = max(run_totals) - min(run_totals)
    confidence = round(max(0.0, min(1.0, 1.0 - (spread / 4.0))), 3)
    needs_human_review = confidence < confidence_threshold

    dim_buckets: dict[str, list[float]] = defaultdict(list)
    dim_refs: dict[str, list[dict[str, Any]]] = {}
    for run in runs:
        for d in run.dimensions:
            dim_buckets[d.dimension].append(d.score)
            dim_refs.setdefault(d.dimension, [ref.model_dump() for ref in d.evidence_refs])

    dimension_scores = [
        {
            "dimension": name,
            "score": round(sum(vals) / len(vals), 2),
            "evidence_refs": dim_refs[name],
        }
        for name, vals in dim_buckets.items()
    ]

    return ConsensusResult(
        overall_score=overall,
        recommendation=calibrate_recommendation(overall),
        confidence=confidence,
        needs_human_review=needs_human_review,
        dimension_scores=dimension_scores,
        summary_md=runs[0].summary_md,
    )
