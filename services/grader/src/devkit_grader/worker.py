import uuid
from pathlib import Path
from typing import Any, Protocol

import yaml

from devkit_grader.consensus import aggregate_consensus
from devkit_grader.deterministic import extract_deterministic_metrics
from devkit_grader.models import (
    DeterministicMetrics,
    EvaluationReport,
    EvidenceRef,
    GraderRunOutput,
    RubricDimensionScore,
)
from devkit_grader.store import GradingStore
from devkit_grader.verifier import EvidenceIndex, verify_grader_output


class GraderLLM(Protocol):
    def evaluate_once(
        self,
        *,
        session_id: str,
        scenario: dict[str, Any],
        rubric: dict[str, Any],
        events: list[dict[str, Any]],
        reference_solution: str,
        metrics: DeterministicMetrics,
    ) -> GraderRunOutput: ...


class DeterministicFallbackGraderLLM:
    """ponytail: Replace with HTTP Frontier LLM (Claude Opus / Gemini Pro) when API keys are set."""

    def evaluate_once(
        self,
        *,
        session_id: str,
        scenario: dict[str, Any],
        rubric: dict[str, Any],
        events: list[dict[str, Any]],
        reference_solution: str,
        metrics: DeterministicMetrics,
    ) -> GraderRunOutput:
        base_score = 3.0
        if metrics.hidden_tests_total > 0:
            base_score = round(1.0 + 4.0 * metrics.hidden_pass_rate, 2)

        idx = EvidenceIndex.from_events(session_id, events)
        first_ref = _pick_first_evidence(events, idx)
        dims = [
            RubricDimensionScore(
                dimension=str(d["key"]),
                score=max(1.0, min(5.0, base_score)),
                rationale="Grounded in deterministic test execution and session evidence.",
                evidence_refs=[first_ref],
            )
            for d in rubric.get("dimensions", [])
        ]
        return GraderRunOutput(
            dimensions=dims,
            summary_md=f"Deterministic evaluation summary for {scenario.get('id', session_id)}.",
        )


def _pick_first_evidence(events: list[dict[str, Any]], idx: EvidenceIndex) -> EvidenceRef:
    for ev in events:
        ev_type = ev.get("type")
        seq = ev.get("seq")
        payload = ev.get("payload", {})
        if ev_type == "transcript":
            ev_id = str(payload.get("id") or f"transcript-{seq}")
            text = idx.get(ev_id) or ""
            if text:
                return EvidenceRef(type="transcript_segment_id", id=ev_id, quote=text[:60])
        if ev_type == "test_run":
            ev_id = str(payload.get("id") or f"test_run-{seq}")
            text = idx.get(ev_id) or ""
            if text:
                return EvidenceRef(type="test_run_id", id=ev_id, quote=text[:60])
    raise ValueError("No non-empty evidence found in session events")


class GradingPipeline:
    """Orchestrates event persistence, deterministic metrics, N=3 LLM runs, and 3-layer verification."""

    def __init__(
        self,
        *,
        store: GradingStore,
        llm: GraderLLM,
        scenarios_dir: Path,
        num_runs: int = 3,
    ) -> None:
        self.store = store
        self.llm = llm
        self.scenarios_dir = scenarios_dir
        self.num_runs = num_runs

    def run_job(self, session_id: str) -> EvaluationReport:
        existing = self.store.get_report(session_id)
        if existing is not None:
            return existing

        inputs = self.store.load_session(session_id)
        self.store.persist_events(session_id, inputs.stream_events)

        scenario = yaml.safe_load(
            (self.scenarios_dir / inputs.scenario_id / "scenario.yaml").read_text("utf-8")
        )
        rubric_ref = scenario["rubric_ref"]
        rubric = yaml.safe_load(
            (self.scenarios_dir / "rubrics" / f"{rubric_ref}.yaml").read_text("utf-8")
        )
        ref_solution = ""
        ref_rel = scenario.get("reference_solution_ref")
        if ref_rel:
            ref_path = self.scenarios_dir / inputs.scenario_id / str(ref_rel)
            if ref_path.is_file():
                ref_solution = ref_path.read_text("utf-8")

        metrics = extract_deterministic_metrics(inputs.stream_events)
        evidence_idx = EvidenceIndex.from_events(session_id, inputs.stream_events)
        weights = {str(d["key"]): float(d["weight"]) for d in rubric.get("dimensions", [])}

        verified_runs: list[GraderRunOutput] = []
        for _ in range(self.num_runs):
            run = self.llm.evaluate_once(
                session_id=session_id,
                scenario=scenario,
                rubric=rubric,
                events=inputs.stream_events,
                reference_solution=ref_solution,
                metrics=metrics,
            )
            verify_grader_output(session_id, run, evidence_idx, metrics)
            verified_runs.append(run)

        consensus = aggregate_consensus(verified_runs, weights)
        report = EvaluationReport(
            id=str(uuid.uuid4()),
            session_id=session_id,
            overall_score=consensus.overall_score,
            recommendation=consensus.recommendation,
            confidence=consensus.confidence,
            needs_human_review=consensus.needs_human_review,
            deterministic_metrics=metrics,
            summary_md=consensus.summary_md,
            rubric_scores=consensus.dimension_scores,
        )
        self.store.save_report(report)
        return report
