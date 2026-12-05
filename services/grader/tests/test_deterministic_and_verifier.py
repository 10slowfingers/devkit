import pytest

from devkit_grader.deterministic import extract_deterministic_metrics
from devkit_grader.models import EvidenceRef, GraderRunOutput, RubricDimensionScore
from devkit_grader.verifier import (
    DeterministicConsistencyError,
    EvidenceIndex,
    EvidenceOwnershipError,
    QuoteMismatchError,
    verify_grader_output,
)


def _sample_events() -> list[dict]:
    return [
        {
            "session_id": "sess-1",
            "seq": 1,
            "source": "agent",
            "type": "transcript",
            "payload": {
                "id": "seg-1",
                "speaker": "candidate",
                "text": "I will use a dict and doubly linked list for O(1) eviction.",
            },
        },
        {
            "session_id": "sess-1",
            "seq": 2,
            "source": "sandbox",
            "type": "code_diff",
            "payload": {"file": "solution.py", "snippet": "class LRUCache:\n    pass"},
        },
        {
            "session_id": "sess-1",
            "seq": 3,
            "source": "sandbox",
            "type": "test_run",
            "payload": {"suite": "public", "passed": 2, "failed": 0, "stderr_excerpt": "2 passed"},
        },
        {
            "session_id": "sess-1",
            "seq": 4,
            "source": "sandbox",
            "type": "test_run",
            "payload": {"suite": "hidden", "passed": 3, "failed": 1, "stderr_excerpt": "1 failed"},
        },
        {
            "session_id": "sess-1",
            "seq": 5,
            "source": "agent",
            "type": "hint_used",
            "payload": {"level": 1},
        },
        {
            "session_id": "sess-1",
            "seq": 6,
            "source": "client",
            "type": "proctoring_flag",
            "payload": {"kind": "large_paste"},
        },
    ]


def _make_run(
    dim_score: float, ev_id: str = "seg-1", quote: str = "O(1) eviction"
) -> GraderRunOutput:
    return GraderRunOutput(
        dimensions=[
            RubricDimensionScore(
                dimension="implementation_quality",
                score=dim_score,
                rationale="Used dict and doubly linked list.",
                evidence_refs=[EvidenceRef(type="transcript_segment_id", id=ev_id, quote=quote)],
            )
        ],
        summary_md="Good progress.",
    )


def test_deterministic_metrics_extraction() -> None:
    metrics = extract_deterministic_metrics(_sample_events())
    assert metrics.public_tests_passed == 2
    assert metrics.public_tests_total == 2
    assert metrics.hidden_tests_passed == 3
    assert metrics.hidden_tests_total == 4
    assert metrics.hidden_pass_rate == pytest.approx(0.75)
    assert metrics.hints_used == 1
    assert metrics.proctoring_flags == 1


def test_three_layer_evidence_verifier_accepts_grounded_and_rejects_hallucinations() -> None:
    events = _sample_events()
    metrics = extract_deterministic_metrics(events)
    idx = EvidenceIndex.from_events("sess-1", events)

    # Layer 1-3 valid
    verify_grader_output("sess-1", _make_run(4.0), idx, metrics)

    # Layer 1: foreign or unknown evidence ID
    with pytest.raises(EvidenceOwnershipError):
        verify_grader_output("sess-1", _make_run(4.0, ev_id="other-session-seg"), idx, metrics)

    # Layer 2: fabricated quote that is not an exact substring of the referenced evidence
    with pytest.raises(QuoteMismatchError):
        verify_grader_output(
            "sess-1",
            _make_run(4.0, ev_id="seg-1", quote="I implemented a red-black tree"),
            idx,
            metrics,
        )

    # Layer 3: high implementation score when 0/4 hidden tests passed
    zero_hidden_events = [
        ev
        if ev.get("seq") != 4
        else {**ev, "payload": {"suite": "hidden", "passed": 0, "failed": 4}}
        for ev in events
    ]
    zero_metrics = extract_deterministic_metrics(zero_hidden_events)
    with pytest.raises(DeterministicConsistencyError):
        verify_grader_output("sess-1", _make_run(4.5), idx, zero_metrics)
