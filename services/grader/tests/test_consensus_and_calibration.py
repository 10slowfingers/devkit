import pytest

from devkit_grader.consensus import aggregate_consensus, calibrate_recommendation
from devkit_grader.models import EvidenceRef, GraderRunOutput, RubricDimensionScore


def _run_with_score(score: float) -> GraderRunOutput:
    return GraderRunOutput(
        dimensions=[
            RubricDimensionScore(
                dimension="problem_decomposition",
                score=score,
                rationale="Clear framing",
                evidence_refs=[
                    EvidenceRef(type="transcript_segment_id", id="seg-1", quote="clear")
                ],
            ),
            RubricDimensionScore(
                dimension="implementation_quality",
                score=score,
                rationale="Clean code",
                evidence_refs=[
                    EvidenceRef(type="transcript_segment_id", id="seg-1", quote="clear")
                ],
            ),
        ],
        summary_md="Summary",
    )


def test_n3_consensus_high_agreement_vs_high_variance() -> None:
    weights = {"problem_decomposition": 0.4, "implementation_quality": 0.6}

    aligned = aggregate_consensus(
        [_run_with_score(4.2), _run_with_score(4.3), _run_with_score(4.1)],
        weights,
    )
    assert aligned.overall_score == pytest.approx(4.2, abs=0.05)
    assert aligned.confidence >= 0.85
    assert aligned.needs_human_review is False
    assert aligned.recommendation == "hire"

    divergent = aggregate_consensus(
        [_run_with_score(4.8), _run_with_score(2.6), _run_with_score(3.9)],
        weights,
    )
    assert divergent.confidence < 0.75
    assert divergent.needs_human_review is True


def test_recommendation_calibration_thresholds() -> None:
    assert calibrate_recommendation(4.6) == "strong_hire"
    assert calibrate_recommendation(4.0) == "hire"
    assert calibrate_recommendation(3.4) == "lean_hire"
    assert calibrate_recommendation(2.7) == "lean_no_hire"
    assert calibrate_recommendation(1.8) == "no_hire"
