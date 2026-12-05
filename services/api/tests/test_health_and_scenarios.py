from pathlib import Path

from fastapi.testclient import TestClient

from devkit_api.app import create_app
from devkit_api.config import Settings


def _make_client() -> TestClient:
    repo_root = Path(__file__).resolve().parents[3]
    settings = Settings(
        scenarios_dir=repo_root / "scenarios",
        in_memory_store=True,
    )
    app = create_app(settings=settings)
    return TestClient(app)


def test_healthz_returns_ok() -> None:
    client = _make_client()
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_list_scenarios_hides_reference_solutions() -> None:
    client = _make_client()
    res = client.get("/v1/scenarios")
    assert res.status_code == 200
    body = res.json()
    ids = {item["id"] for item in body["scenarios"]}
    assert "coding-lru-cache-v1" in ids
    assert "behavioral-tech-lead-v1" in ids

    serialized = res.text
    assert "reference_solution_ref" not in serialized
    assert "solutions/coding-lru-cache-v1.md" not in serialized
