from typing import Any

from devkit_grader.models import DeterministicMetrics, GraderRunOutput


class EvidenceOwnershipError(ValueError):
    """Raised when an evidence reference ID does not belong to the graded session."""


class QuoteMismatchError(ValueError):
    """Raised when an evidence quote is not an exact substring of the referenced artifact."""


class DeterministicConsistencyError(ValueError):
    """Raised when an LLM score contradicts deterministic test/SLO evidence."""


class EvidenceIndex:
    """Session-scoped lookup mapping evidence IDs to exact searchable text."""

    def __init__(self, session_id: str, items: dict[str, str]) -> None:
        self.session_id = session_id
        self._items = items

    @classmethod
    def from_events(cls, session_id: str, events: list[dict[str, Any]]) -> "EvidenceIndex":
        items: dict[str, str] = {}
        for ev in events:
            if ev.get("session_id") != session_id:
                continue
            ev_type = ev.get("type")
            seq = ev.get("seq")
            payload = ev.get("payload", {})
            if ev_type == "transcript":
                seg_id = str(payload.get("id") or f"transcript-{seq}")
                items[seg_id] = str(payload.get("text", ""))
            elif ev_type in ("code_diff", "code_snapshot"):
                ref_id = str(payload.get("id") or f"{ev_type}-{seq}")
                items[ref_id] = f"{payload.get('snippet', '')}\n{payload.get('content', '')}"
            elif ev_type == "terminal_cmd":
                cmd_id = str(payload.get("id") or f"terminal_cmd-{seq}")
                items[cmd_id] = (
                    f"{payload.get('cmd', '')}\n"
                    f"{payload.get('stdout_excerpt', '')}\n"
                    f"{payload.get('stderr_excerpt', '')}"
                )
            elif ev_type == "test_run":
                test_id = str(payload.get("id") or f"test_run-{seq}")
                items[test_id] = str(payload.get("stderr_excerpt", ""))
        return cls(session_id=session_id, items=items)

    def get(self, evidence_id: str) -> str | None:
        return self._items.get(evidence_id)


def verify_grader_output(
    session_id: str,
    run: GraderRunOutput,
    evidence_index: EvidenceIndex,
    metrics: DeterministicMetrics,
) -> None:
    """Enforce 3-layer evidence verification on a single LLM grader output."""
    if evidence_index.session_id != session_id:
        raise EvidenceOwnershipError("Evidence index belongs to a different session")

    for dim in run.dimensions:
        for ref in dim.evidence_refs:
            source_text = evidence_index.get(ref.id)
            if source_text is None:
                raise EvidenceOwnershipError(
                    f"Evidence ID {ref.id!r} does not exist in session {session_id!r}"
                )
            if ref.quote not in source_text:
                raise QuoteMismatchError(
                    f"Quote {ref.quote!r} not found verbatim in evidence {ref.id!r}"
                )

        if (
            dim.dimension == "implementation_quality"
            and metrics.hidden_tests_total > 0
            and metrics.hidden_tests_passed == 0
            and dim.score >= 4.0
        ):
            raise DeterministicConsistencyError(
                "implementation_quality score >= 4.0 contradicts 0 passing hidden tests"
            )
