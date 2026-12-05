from pathlib import Path

from devkit_grader.models import EvidenceRef, GraderRunOutput, RubricDimensionScore
from devkit_grader.store import InMemoryGradingStore, PostgresGradingQueue
from devkit_grader.worker import GradingPipeline


class _StubGraderLLM:
    def __init__(self) -> None:
        self.calls = 0
        self.captured_ref_solutions: list[str] = []

    def evaluate_once(
        self,
        *,
        session_id: str,
        scenario: dict,
        rubric: dict,
        events: list[dict],
        reference_solution: str,
        metrics,
    ) -> GraderRunOutput:
        self.calls += 1
        self.captured_ref_solutions.append(reference_solution)
        dims = [
            RubricDimensionScore(
                dimension=d["key"],
                score=4.2,
                rationale="Grounded in transcript and hidden tests.",
                evidence_refs=[
                    EvidenceRef(
                        type="transcript_segment_id",
                        id="seg-1",
                        quote="doubly linked list",
                    )
                ],
            )
            for d in rubric["dimensions"]
        ]
        return GraderRunOutput(dimensions=dims, summary_md="Strong O(1) LRU Cache solution.")


def test_pipeline_persists_events_reads_reference_solution_and_is_idempotent() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    store = InMemoryGradingStore()
    events = [
        {
            "session_id": "sess-gr-1",
            "seq": 1,
            "source": "agent",
            "type": "transcript",
            "payload": {
                "id": "seg-1",
                "speaker": "candidate",
                "text": "Using a hash map with a doubly linked list gives O(1).",
            },
        },
        {
            "session_id": "sess-gr-1",
            "seq": 2,
            "source": "sandbox",
            "type": "test_run",
            "payload": {"suite": "hidden", "passed": 4, "failed": 0, "stderr_excerpt": "4 passed"},
        },
    ]
    store.seed_session(
        session_id="sess-gr-1",
        scenario_id="coding-lru-cache-v1",
        stream_events=events,
    )

    llm = _StubGraderLLM()
    pipeline = GradingPipeline(
        store=store,
        llm=llm,
        scenarios_dir=repo_root / "scenarios",
    )

    report = pipeline.run_job("sess-gr-1")
    assert report.overall_score == 4.2
    assert report.recommendation == "hire"
    assert report.needs_human_review is False
    assert llm.calls == 3
    assert any("sentinel nodes" in sol for sol in llm.captured_ref_solutions)
    assert len(store.get_persisted_events("sess-gr-1")) == 2
    assert store.get_session_status("sess-gr-1") == "completed"

    # Idempotent re-run returns saved report without invoking LLM again
    report_again = pipeline.run_job("sess-gr-1")
    assert report_again.id == report.id
    assert llm.calls == 3


def test_postgres_queue_uses_skip_locked() -> None:
    assert "FOR UPDATE SKIP LOCKED" in PostgresGradingQueue.CLAIM_JOB_SQL
