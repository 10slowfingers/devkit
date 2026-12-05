from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SandboxAllocation:
    pod_ref: str
    ready: bool
    ready_eta_seconds: int
    wss_url: str


class SandboxClient(Protocol):
    def provision_or_claim(
        self, *, session_id: str, mode: str, template: str
    ) -> SandboxAllocation: ...

    def release(self, *, session_id: str) -> None: ...


class LocalStubSandboxClient:
    """ponytail: Replace with gRPC SandboxService client in Slice 2 (services/sandbox-orch)."""

    def __init__(self, gateway_wss_url: str) -> None:
        self._gateway_wss_url = gateway_wss_url.rstrip("/")

    def provision_or_claim(self, *, session_id: str, mode: str, template: str) -> SandboxAllocation:
        if mode == "behavioral":
            return SandboxAllocation(
                pod_ref="none",
                ready=True,
                ready_eta_seconds=0,
                wss_url=f"{self._gateway_wss_url}/ws/sessions/{session_id}",
            )
        return SandboxAllocation(
            pod_ref=f"stub-gvisor-{session_id[:8]}",
            ready=True,
            ready_eta_seconds=0,
            wss_url=f"{self._gateway_wss_url}/ws/sessions/{session_id}",
        )

    def release(self, *, session_id: str) -> None:
        return None
