import json
from dataclasses import dataclass
from typing import Any, Protocol

import psycopg
from psycopg.rows import dict_row

from devkit_grader.models import EvaluationReport


@dataclass
class SessionInputs:
    session_id: str
    scenario_id: str
    stream_events: list[dict[str, Any]]


class GradingStore(Protocol):
    def load_session(self, session_id: str) -> SessionInputs: ...

    def persist_events(self, session_id: str, events: list[dict[str, Any]]) -> None: ...

    def get_report(self, session_id: str) -> EvaluationReport | None: ...

    def save_report(self, report: EvaluationReport) -> None: ...


class InMemoryGradingStore:
    def __init__(self) -> None:
        self._sessions: dict[str, SessionInputs] = {}
        self._persisted: dict[str, list[dict[str, Any]]] = {}
        self._reports: dict[str, EvaluationReport] = {}
        self._statuses: dict[str, str] = {}

    def seed_session(
        self,
        *,
        session_id: str,
        scenario_id: str,
        stream_events: list[dict[str, Any]],
    ) -> None:
        self._sessions[session_id] = SessionInputs(
            session_id=session_id,
            scenario_id=scenario_id,
            stream_events=list(stream_events),
        )
        self._statuses[session_id] = "grading"

    def load_session(self, session_id: str) -> SessionInputs:
        return self._sessions[session_id]

    def persist_events(self, session_id: str, events: list[dict[str, Any]]) -> None:
        self._persisted[session_id] = [ev for ev in events if ev.get("type") != "activity"]

    def get_persisted_events(self, session_id: str) -> list[dict[str, Any]]:
        return list(self._persisted.get(session_id, []))

    def get_session_status(self, session_id: str) -> str:
        return self._statuses.get(session_id, "unknown")

    def get_report(self, session_id: str) -> EvaluationReport | None:
        return self._reports.get(session_id)

    def save_report(self, report: EvaluationReport) -> None:
        self._reports[report.session_id] = report
        self._statuses[report.session_id] = "completed"


class PostgresGradingQueue:
    """PostgreSQL SKIP LOCKED grading job queue."""

    CLAIM_JOB_SQL = """
    WITH next_job AS (
      SELECT id, session_id, attempts
      FROM grading_jobs
      WHERE status IN ('pending', 'failed')
        AND run_after <= now()
        AND attempts < 5
      ORDER BY created_at
      LIMIT 1
      FOR UPDATE SKIP LOCKED
    )
    UPDATE grading_jobs j
    SET status = 'running',
        attempts = j.attempts + 1,
        updated_at = now()
    FROM next_job
    WHERE j.id = next_job.id
    RETURNING j.id::text AS job_id, j.session_id, j.attempts;
    """

    def __init__(self, database_url: str) -> None:
        self._dsn = database_url

    def claim_next_job(self) -> dict[str, Any] | None:
        with psycopg.connect(self._dsn, row_factory=dict_row) as conn:
            row = conn.execute(self.CLAIM_JOB_SQL).fetchone()
            conn.commit()
            return dict(row) if row is not None else None

    def mark_completed(self, job_id: str) -> None:
        with psycopg.connect(self._dsn) as conn:
            conn.execute(
                "UPDATE grading_jobs SET status = 'completed', updated_at = now() WHERE id = %s::uuid",
                (job_id,),
            )
            conn.commit()

    def mark_retry(self, job_id: str, error_msg: str, delay_seconds: int) -> None:
        with psycopg.connect(self._dsn) as conn:
            conn.execute(
                """
                UPDATE grading_jobs
                SET status = 'failed',
                    last_error = %s,
                    run_after = now() + (%s || ' seconds')::interval,
                    updated_at = now()
                WHERE id = %s::uuid
                """,
                (error_msg[:1000], str(delay_seconds), job_id),
            )
            conn.commit()

    def save_report(self, report: EvaluationReport) -> None:
        with psycopg.connect(self._dsn) as conn:
            conn.execute(
                """
                INSERT INTO evaluation_reports (
                  id, session_id, overall_score, recommendation, confidence,
                  needs_human_review, deterministic_metrics_jsonb, summary_md
                )
                VALUES (%s::uuid, %s, %s, %s, %s, %s, %s::jsonb, %s)
                ON CONFLICT (session_id) DO NOTHING
                """,
                (
                    report.id,
                    report.session_id,
                    report.overall_score,
                    report.recommendation,
                    report.confidence,
                    report.needs_human_review,
                    json.dumps(report.deterministic_metrics.model_dump()),
                    report.summary_md,
                ),
            )
            for rs in report.rubric_scores:
                conn.execute(
                    """
                    INSERT INTO rubric_scores (report_id, dimension, score, evidence_refs)
                    VALUES (%s::uuid, %s, %s, %s::jsonb)
                    """,
                    (
                        report.id,
                        rs["dimension"],
                        rs["score"],
                        json.dumps(rs.get("evidence_refs", [])),
                    ),
                )
            conn.execute(
                "UPDATE interview_sessions SET status = 'completed' WHERE id = %s",
                (report.session_id,),
            )
            conn.commit()
