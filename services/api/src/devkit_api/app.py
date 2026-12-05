import json
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

from devkit_api.config import Settings
from devkit_api.models import (
    ALL_EVENT_TYPES,
    CLIENT_ALLOWED_TYPES,
    CreateSessionRequest,
    CreateSessionResponse,
    EndSessionResponse,
    IngestEventRequest,
    IngestEventResponse,
    SessionRecord,
    SessionStatusResponse,
)
from devkit_api.sandbox_client import GrpcSandboxClient, LocalStubSandboxClient, SandboxClient
from devkit_api.scenarios import load_scenarios
from devkit_api.store import (
    DEFAULT_PERSONAL_ORG_ID,
    EventStream,
    InMemoryEventStream,
    InMemoryStore,
    PostgresStore,
    RedisEventStream,
    SessionStore,
)
from devkit_api.tokens import mint_gateway_token, mint_livekit_token


def _load_event_schema(settings: Settings) -> dict[str, Any] | None:
    if settings.event_schema_path.is_file():
        return json.loads(settings.event_schema_path.read_text(encoding="utf-8"))
    return None


def create_app(
    settings: Settings | None = None,
    store: SessionStore | None = None,
    event_stream: EventStream | None = None,
    sandbox_client: SandboxClient | None = None,
) -> FastAPI:
    cfg = settings or Settings()
    schema = _load_event_schema(cfg)

    if store is None:
        store = InMemoryStore() if cfg.in_memory_store else PostgresStore(cfg.database_url)
    if event_stream is None:
        event_stream = (
            InMemoryEventStream(schema)
            if cfg.in_memory_store
            else RedisEventStream(cfg.redis_url, schema)
        )
    if sandbox_client is None:
        if cfg.sandbox_orch_addr and not cfg.in_memory_store:
            sandbox_client = GrpcSandboxClient(cfg.sandbox_orch_addr)
        else:
            sandbox_client = LocalStubSandboxClient(cfg.gateway_wss_url)

    scenarios = load_scenarios(cfg.scenarios_dir)
    app = FastAPI(title="DevKit Control Plane API", version="0.1.0")

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/v1/scenarios")
    def list_scenarios() -> dict[str, list[dict[str, Any]]]:
        return {"scenarios": [s.model_dump() for s in scenarios.values()]}

    @app.post(
        "/v1/sessions", status_code=status.HTTP_201_CREATED, response_model=CreateSessionResponse
    )
    def create_session(req: CreateSessionRequest) -> CreateSessionResponse:
        scenario = scenarios.get(req.scenario_version_id)
        if scenario is None:
            raise HTTPException(status_code=404, detail="Scenario not found")
        if req.language not in scenario.languages:
            raise HTTPException(status_code=422, detail="Unsupported language for scenario")

        session_id = uuid.uuid4().hex
        room_name = f"devkit-{session_id}"
        now = datetime.now(UTC)
        expires_at = now + timedelta(minutes=scenario.duration_minutes + 10)

        allocation = sandbox_client.provision_or_claim(
            session_id=session_id,
            mode=req.mode,
            template=scenario.id,
        )
        initial_status = "active" if allocation.ready else "provisioning"

        record = SessionRecord(
            id=session_id,
            org_id=DEFAULT_PERSONAL_ORG_ID,
            scenario_version_id=scenario.id,
            mode=req.mode,
            language=req.language,
            status=initial_status,
            proctoring_level=req.proctoring_level,
            sandbox_pod_ref=allocation.pod_ref,
            livekit_room_name=room_name,
            sandbox_ready=allocation.ready,
            ready_eta_seconds=allocation.ready_eta_seconds,
            started_at=now,
            expires_at=expires_at,
        )
        store.create_session(record)
        event_stream.append(
            session_id=session_id,
            source="system",
            event_type="session_state",
            payload={"status": initial_status, "mode": req.mode},
        )

        lk_token = mint_livekit_token(
            api_key=cfg.livekit_api_key,
            api_secret=cfg.livekit_api_secret,
            room_name=room_name,
            identity=f"candidate-{session_id[:8]}",
            ttl_seconds=(scenario.duration_minutes + 10) * 60,
        )
        gw_token = mint_gateway_token(
            secret=cfg.gateway_jwt_secret,
            session_id=session_id,
        )
        return CreateSessionResponse(
            session_id=session_id,
            status=initial_status,
            livekit_url=cfg.livekit_url,
            livekit_token=lk_token,
            gateway_token=gw_token,
            gateway_wss_url=allocation.wss_url,
        )

    @app.get("/v1/sessions/{session_id}", response_model=SessionStatusResponse)
    def get_session(session_id: str) -> SessionStatusResponse:
        session = store.get_session(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return SessionStatusResponse(
            session_id=session.id,
            status=session.status,
            mode=session.mode,
            language=session.language,
            sandbox_ready=session.sandbox_ready,
            ready_eta_seconds=session.ready_eta_seconds,
            expires_at=session.expires_at,
        )

    @app.post(
        "/v1/sessions/{session_id}/events",
        status_code=status.HTTP_201_CREATED,
        response_model=IngestEventResponse,
    )
    def ingest_event(session_id: str, req: IngestEventRequest) -> IngestEventResponse:
        if req.type not in ALL_EVENT_TYPES:
            raise HTTPException(status_code=422, detail="Unknown event type")
        if req.type not in CLIENT_ALLOWED_TYPES:
            raise HTTPException(
                status_code=403,
                detail="Server-authoritative event types cannot be submitted by client",
            )

        session = store.get_session(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")
        if session.status != "active":
            raise HTTPException(status_code=409, detail="Session is not active")

        entry = event_stream.append(
            session_id=session_id,
            source="client",
            event_type=req.type,
            payload=req.payload,
            client_ts_ms=req.client_ts_ms,
        )
        return IngestEventResponse(
            seq=entry["seq"],
            server_ts_ms=entry["server_ts_ms"],
            persisted=entry["persisted"],
        )

    @app.post(
        "/v1/sessions/{session_id}/end",
        status_code=status.HTTP_202_ACCEPTED,
        response_model=EndSessionResponse,
    )
    def end_session(session_id: str) -> EndSessionResponse:
        session = store.get_session(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")
        if session.status in ("completed", "aborted"):
            raise HTTPException(status_code=409, detail="Session already finalized")
        if session.status == "grading" and session.grading_job_id is not None:
            return EndSessionResponse(status="grading", job_id=session.grading_job_id)

        sandbox_client.release(session_id=session_id)
        updated, job_id = store.start_grading(session_id, datetime.now(UTC))
        event_stream.append(
            session_id=session_id,
            source="system",
            event_type="session_state",
            payload={"status": updated.status, "job_id": job_id},
        )
        return EndSessionResponse(status=updated.status, job_id=job_id)

    @app.get("/v1/reports/{session_id}")
    def get_report(session_id: str) -> JSONResponse:
        session = store.get_session(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")
        report = store.get_report(session_id)
        if report is None:
            return JSONResponse(status_code=202, content={"status": session.status})
        return JSONResponse(status_code=200, content=report.model_dump())

    return app


app = create_app()
