from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from devkit_api.app import create_app
from devkit_api.config import Settings
from devkit_api.store import InMemoryEventStream, InMemoryStore


def _make_client():
    repo_root = Path(__file__).resolve().parents[3]
    settings = Settings(scenarios_dir=repo_root / "scenarios", in_memory_store=True)
    store = InMemoryStore()
    stream = InMemoryEventStream()
    app = create_app(settings=settings, store=store, event_stream=stream)
    return TestClient(app), stream


def _create_active_session(client: TestClient) -> str:
    res = client.post(
        "/v1/sessions",
        json={
            "scenario_version_id": "coding-lru-cache-v1",
            "mode": "coding",
            "language": "tr",
        },
    )
    assert res.status_code == 201
    return res.json()["session_id"]


def test_client_allowed_events_persist_and_increment_seq() -> None:
    client, stream = _make_client()
    session_id = _create_active_session(client)

    res1 = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"type": "proctoring_flag", "client_ts_ms": 1000, "payload": {"kind": "tab_blur"}},
    )
    assert res1.status_code == 201
    b1 = res1.json()
    assert b1["seq"] == 2
    assert b1["persisted"] is True
    assert isinstance(b1["server_ts_ms"], int)

    res2 = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"type": "diagram_diff", "payload": {"nodes_added": 1}},
    )
    assert res2.status_code == 201
    assert res2.json()["seq"] == 3

    events = stream.read_all(session_id)
    assert [e["source"] for e in events] == ["system", "client", "client"]


def test_activity_event_is_not_persisted() -> None:
    client, _stream = _make_client()
    session_id = _create_active_session(client)

    res = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"type": "activity", "payload": {"keystrokes_last_4s": 18}},
    )
    assert res.status_code == 201
    assert res.json()["persisted"] is False


@pytest.mark.parametrize(
    "forbidden_type",
    [
        "test_run",
        "terminal_cmd",
        "code_diff",
        "code_snapshot",
        "transcript",
        "hint_used",
        "session_state",
    ],
)
def test_client_cannot_submit_server_authoritative_events(forbidden_type: str) -> None:
    client, stream = _make_client()
    session_id = _create_active_session(client)

    res = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"type": forbidden_type, "payload": {"forged": True}},
    )
    assert res.status_code == 403
    assert len(stream.read_all(session_id)) == 1


def test_events_rejected_when_session_not_active() -> None:
    client, _stream = _make_client()
    session_id = _create_active_session(client)
    assert client.post(f"/v1/sessions/{session_id}/end").status_code == 202

    res = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"type": "proctoring_flag", "payload": {"kind": "tab_blur"}},
    )
    assert res.status_code == 409
