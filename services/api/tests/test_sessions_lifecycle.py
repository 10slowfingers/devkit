from pathlib import Path

import jwt
from fastapi.testclient import TestClient

from devkit_api.app import create_app
from devkit_api.config import Settings
from devkit_api.models import ReportRecord
from devkit_api.store import InMemoryEventStream, InMemoryStore


def _make_app_and_deps():
    repo_root = Path(__file__).resolve().parents[3]
    settings = Settings(
        scenarios_dir=repo_root / "scenarios",
        in_memory_store=True,
        livekit_api_key="test_lk_key",
        livekit_api_secret="test_lk_secret_at_least_32_characters_long",
        gateway_jwt_secret="test_gw_secret_at_least_32_characters_long",
    )
    store = InMemoryStore()
    stream = InMemoryEventStream()
    app = create_app(settings=settings, store=store, event_stream=stream)
    return TestClient(app), settings, store, stream


def test_create_session_mints_tokens_and_emits_initial_event() -> None:
    client, settings, _store, stream = _make_app_and_deps()

    res = client.post(
        "/v1/sessions",
        json={
            "scenario_version_id": "coding-lru-cache-v1",
            "mode": "coding",
            "language": "tr",
        },
    )
    assert res.status_code == 201
    data = res.json()
    session_id = data["session_id"]
    assert data["status"] == "active"
    assert data["gateway_wss_url"].endswith(session_id) or session_id in data["gateway_wss_url"]

    lk_claims = jwt.decode(
        data["livekit_token"],
        settings.livekit_api_secret,
        algorithms=["HS256"],
    )
    assert lk_claims["video"]["room"] == f"devkit-{session_id}"
    assert lk_claims["video"]["roomJoin"] is True

    gw_claims = jwt.decode(
        data["gateway_token"],
        settings.gateway_jwt_secret,
        algorithms=["HS256"],
    )
    assert gw_claims["sub"] == session_id
    assert gw_claims["scope"] == ["pty", "fs", "tests"]
    assert 60 <= gw_claims["exp"] - gw_claims["iat"] <= 960

    events = stream.read_all(session_id)
    assert len(events) == 1
    assert events[0]["seq"] == 1
    assert events[0]["source"] == "system"
    assert events[0]["type"] == "session_state"


def test_create_session_rejects_unknown_scenario_and_bad_language() -> None:
    client, _settings, _store, _stream = _make_app_and_deps()

    res_missing = client.post(
        "/v1/sessions",
        json={
            "scenario_version_id": "nonexistent-v9",
            "mode": "coding",
            "language": "tr",
        },
    )
    assert res_missing.status_code == 404

    res_lang = client.post(
        "/v1/sessions",
        json={
            "scenario_version_id": "coding-lru-cache-v1",
            "mode": "coding",
            "language": "de",
        },
    )
    assert res_lang.status_code == 422


def test_get_end_and_report_lifecycle() -> None:
    client, _settings, store, _stream = _make_app_and_deps()

    create_res = client.post(
        "/v1/sessions",
        json={
            "scenario_version_id": "coding-lru-cache-v1",
            "mode": "coding",
            "language": "en",
        },
    )
    session_id = create_res.json()["session_id"]

    get_res = client.get(f"/v1/sessions/{session_id}")
    assert get_res.status_code == 200
    assert get_res.json()["sandbox_ready"] is True
    assert "expires_at" in get_res.json()

    assert client.get("/v1/sessions/unknown-id").status_code == 404

    end_res_1 = client.post(f"/v1/sessions/{session_id}/end")
    assert end_res_1.status_code == 202
    assert end_res_1.json()["status"] == "grading"
    job_id = end_res_1.json()["job_id"]

    # Idempotent end returns the same grading job
    end_res_2 = client.post(f"/v1/sessions/{session_id}/end")
    assert end_res_2.status_code == 202
    assert end_res_2.json()["job_id"] == job_id

    pending_report = client.get(f"/v1/reports/{session_id}")
    assert pending_report.status_code == 202
    assert pending_report.json()["status"] == "grading"

    # Once report is saved and session completed, report is 200 and end is 409
    store.save_report(
        ReportRecord(
            id="rep-1",
            session_id=session_id,
            overall_score=4.2,
            recommendation="hire",
            confidence=0.92,
            needs_human_review=False,
            deterministic_metrics={"hidden_tests_passed": 4, "hidden_tests_total": 4},
            summary_md="Solid O(1) implementation.",
            rubric_scores=[],
            artifacts=[],
        )
    )
    ready_report = client.get(f"/v1/reports/{session_id}")
    assert ready_report.status_code == 200
    assert ready_report.json()["overall_score"] == 4.2

    assert client.post(f"/v1/sessions/{session_id}/end").status_code == 409
