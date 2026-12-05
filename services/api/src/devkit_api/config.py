from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_scenarios_dir() -> Path:
    # Locate repo-root/scenarios when running from services/api or repo root.
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "scenarios"
        if candidate.is_dir():
            return candidate
    return Path("scenarios")


def _default_schema_path() -> Path:
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "packages" / "event-schema" / "schemas" / "event-envelope.schema.json"
        if candidate.is_file():
            return candidate
    return Path("packages/event-schema/schemas/event-envelope.schema.json")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://devkit:devkit@localhost:5432/devkit"
    redis_url: str = "redis://localhost:6379/0"
    in_memory_store: bool = False

    livekit_url: str = "ws://localhost:7880"
    livekit_api_key: str = "devkey"
    livekit_api_secret: str = "devsecret_must_be_at_least_32_chars_long"

    api_jwt_secret: str = "dev_api_jwt_secret_at_least_32_chars"
    gateway_jwt_secret: str = "dev_gateway_jwt_secret_at_least_32_chars"
    gateway_wss_url: str = "ws://localhost:8090"
    sandbox_orch_addr: str = ""

    scenarios_dir: Path = _default_scenarios_dir()
    event_schema_path: Path = _default_schema_path()
