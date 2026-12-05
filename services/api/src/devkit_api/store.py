import json
import time
import uuid
from collections import defaultdict
from datetime import UTC, datetime
from typing import Any, Protocol

import jsonschema
import psycopg
import redis
from psycopg.rows import dict_row

from devkit_api.models import NON_PERSISTED_TYPES, ReportRecord, SessionRecord

DEFAULT_PERSONAL_ORG_ID = "00000000-0000-0000-0000-000000000001"


class EventStream(Protocol):
    def append(
        self,
        *,
        session_id: str,
        source: str,
        event_type: str,
        payload: dict[str, Any],
        client_ts_ms: int | None = None,
    ) -> dict[str, Any]: ...

    def read_all(self, session_id: str) -> list[dict[str, Any]]: ...


class SessionStore(Protocol):
    def create_session(self, session: SessionRecord) -> None: ...

    def get_session(self, session_id: str) -> SessionRecord | None: ...

    def start_grading(self, session_id: str, ended_at: datetime) -> tuple[SessionRecord, str]: ...

    def save_report(self, report: ReportRecord) -> None: ...

    def get_report(self, session_id: str) -> ReportRecord | None: ...


def _build_validated_envelope(
    *,
    session_id: str,
    seq: int,
    source: str,
    event_type: str,
    payload: dict[str, Any],
    client_ts_ms: int | None,
    schema: dict[str, Any] | None,
) -> dict[str, Any]:
    envelope: dict[str, Any] = {
        "session_id": session_id,
        "seq": seq,
        "server_ts_ms": int(time.time() * 1000),
        "source": source,
        "type": event_type,
        "payload": payload,
    }
    if client_ts_ms is not None:
        envelope["client_ts_ms"] = client_ts_ms

    if schema is not None:
        jsonschema.validate(instance=envelope, schema=schema)
    return envelope


class InMemoryEventStream:
    def __init__(self, envelope_schema: dict[str, Any] | None = None) -> None:
        self._streams: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self._seqs: dict[str, int] = defaultdict(int)
        self._schema = envelope_schema

    def append(
        self,
        *,
        session_id: str,
        source: str,
        event_type: str,
        payload: dict[str, Any],
        client_ts_ms: int | None = None,
    ) -> dict[str, Any]:
        self._seqs[session_id] += 1
        envelope = _build_validated_envelope(
            session_id=session_id,
            seq=self._seqs[session_id],
            source=source,
            event_type=event_type,
            payload=payload,
            client_ts_ms=client_ts_ms,
            schema=self._schema,
        )
        self._streams[session_id].append(envelope)
        return {**envelope, "persisted": event_type not in NON_PERSISTED_TYPES}

    def read_all(self, session_id: str) -> list[dict[str, Any]]:
        return list(self._streams.get(session_id, []))


class RedisEventStream:
    def __init__(self, redis_url: str, envelope_schema: dict[str, Any] | None = None) -> None:
        self._client = redis.Redis.from_url(redis_url, decode_responses=True)
        self._schema = envelope_schema

    def append(
        self,
        *,
        session_id: str,
        source: str,
        event_type: str,
        payload: dict[str, Any],
        client_ts_ms: int | None = None,
    ) -> dict[str, Any]:
        seq = int(self._client.incr(f"session:{session_id}:seq"))
        envelope = _build_validated_envelope(
            session_id=session_id,
            seq=seq,
            source=source,
            event_type=event_type,
            payload=payload,
            client_ts_ms=client_ts_ms,
            schema=self._schema,
        )
        self._client.xadd(
            f"session:{session_id}:events",
            {"envelope": json.dumps(envelope)},
        )
        return {**envelope, "persisted": event_type not in NON_PERSISTED_TYPES}

    def read_all(self, session_id: str) -> list[dict[str, Any]]:
        entries = self._client.xrange(f"session:{session_id}:events")
        return [json.loads(fields["envelope"]) for _, fields in entries]


class InMemoryStore:
    def __init__(self) -> None:
        self._sessions: dict[str, SessionRecord] = {}
        self._reports: dict[str, ReportRecord] = {}

    def create_session(self, session: SessionRecord) -> None:
        self._sessions[session.id] = session

    def get_session(self, session_id: str) -> SessionRecord | None:
        return self._sessions.get(session_id)

    def start_grading(self, session_id: str, ended_at: datetime) -> tuple[SessionRecord, str]:
        session = self._sessions[session_id]
        if session.grading_job_id is not None:
            return session, session.grading_job_id
        job_id = str(uuid.uuid4())
        updated = session.model_copy(
            update={
                "status": "grading",
                "ended_at": ended_at,
                "grading_job_id": job_id,
            }
        )
        self._sessions[session_id] = updated
        return updated, job_id

    def save_report(self, report: ReportRecord) -> None:
        self._reports[report.session_id] = report
        session = self._sessions.get(report.session_id)
        if session is not None:
            self._sessions[report.session_id] = session.model_copy(update={"status": "completed"})

    def get_report(self, session_id: str) -> ReportRecord | None:
        return self._reports.get(session_id)


class PostgresStore:
    """PostgreSQL store using psycopg3; uses personal default org in Phase 0."""

    def __init__(self, database_url: str) -> None:
        self._dsn = database_url

    def _connect(self) -> psycopg.Connection[dict[str, Any]]:
        return psycopg.connect(self._dsn, row_factory=dict_row)

    def _ensure_personal_org(self, conn: psycopg.Connection[dict[str, Any]], org_id: str) -> None:
        conn.execute(
            """
            INSERT INTO organizations (id, name, org_type)
            VALUES (%s::uuid, 'personal-default', 'personal')
            ON CONFLICT (id) DO NOTHING
            """,
            (org_id,),
        )

    def create_session(self, session: SessionRecord) -> None:
        with self._connect() as conn:
            self._ensure_personal_org(conn, session.org_id)
            conn.execute(
                """
                INSERT INTO interview_sessions (
                  id, org_id, scenario_version_id, mode, language, status,
                  proctoring_level, sandbox_pod_ref, livekit_room_name, started_at
                )
                VALUES (%s, %s::uuid, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    session.id,
                    session.org_id,
                    session.scenario_version_id,
                    session.mode,
                    session.language,
                    session.status,
                    session.proctoring_level,
                    session.sandbox_pod_ref,
                    session.livekit_room_name,
                    session.started_at,
                ),
            )
            conn.commit()

    def get_session(self, session_id: str) -> SessionRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT s.*, j.id::text AS grading_job_id
                FROM interview_sessions s
                LEFT JOIN grading_jobs j ON j.session_id = s.id
                WHERE s.id = %s
                """,
                (session_id,),
            ).fetchone()
        if row is None:
            return None
        started = row["started_at"]
        if started.tzinfo is None:
            started = started.replace(tzinfo=UTC)
        expires = datetime.fromtimestamp(started.timestamp() + 3600, tz=UTC)
        return SessionRecord(
            id=row["id"],
            org_id=str(row["org_id"]),
            scenario_version_id=row["scenario_version_id"],
            mode=row["mode"],
            language=row["language"],
            status=row["status"],
            proctoring_level=row["proctoring_level"],
            sandbox_pod_ref=row["sandbox_pod_ref"],
            livekit_room_name=row["livekit_room_name"],
            sandbox_ready=row["status"] == "active",
            ready_eta_seconds=0,
            started_at=started,
            expires_at=expires,
            ended_at=row["ended_at"],
            grading_job_id=row["grading_job_id"],
        )

    def start_grading(self, session_id: str, ended_at: datetime) -> tuple[SessionRecord, str]:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE interview_sessions
                SET status = 'grading', ended_at = COALESCE(ended_at, %s)
                WHERE id = %s
                """,
                (ended_at, session_id),
            )
            conn.execute(
                """
                INSERT INTO grading_jobs (session_id, status)
                VALUES (%s, 'pending')
                ON CONFLICT (session_id) DO NOTHING
                """,
                (session_id,),
            )
            row = conn.execute(
                "SELECT id::text AS job_id FROM grading_jobs WHERE session_id = %s",
                (session_id,),
            ).fetchone()
            conn.commit()
        session = self.get_session(session_id)
        assert session is not None and row is not None
        return session, row["job_id"]

    def save_report(self, report: ReportRecord) -> None:
        with self._connect() as conn:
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
                    json.dumps(report.deterministic_metrics),
                    report.summary_md,
                ),
            )
            conn.execute(
                "UPDATE interview_sessions SET status = 'completed' WHERE id = %s",
                (report.session_id,),
            )
            conn.commit()

    def get_report(self, session_id: str) -> ReportRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM evaluation_reports WHERE session_id = %s",
                (session_id,),
            ).fetchone()
            if row is None:
                return None
            scores = conn.execute(
                "SELECT dimension, score::float AS score, evidence_refs FROM rubric_scores WHERE report_id = %s",
                (row["id"],),
            ).fetchall()
        return ReportRecord(
            id=str(row["id"]),
            session_id=row["session_id"],
            overall_score=float(row["overall_score"]),
            recommendation=row["recommendation"],
            confidence=float(row["confidence"]),
            needs_human_review=bool(row["needs_human_review"]),
            deterministic_metrics=row["deterministic_metrics_jsonb"],
            summary_md=row["summary_md"],
            human_override_decision=row["human_override_decision"],
            rubric_scores=list(scores),
            artifacts=[],
        )
