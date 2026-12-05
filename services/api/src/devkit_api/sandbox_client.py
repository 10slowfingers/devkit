from dataclasses import dataclass
from typing import Protocol

import grpc

from devkit_api.sandboxpb import sandbox_pb2, sandbox_pb2_grpc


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


class GrpcSandboxClient:
    """gRPC client talking to services/sandbox-orch SandboxService."""

    def __init__(self, target: str, timeout_seconds: float = 10.0) -> None:
        self._channel = grpc.insecure_channel(target)
        self._stub = sandbox_pb2_grpc.SandboxServiceStub(self._channel)
        self._timeout = timeout_seconds

    def provision_or_claim(self, *, session_id: str, mode: str, template: str) -> SandboxAllocation:
        resp = self._stub.Claim(
            sandbox_pb2.ClaimRequest(
                session_id=session_id,
                mode=mode,
                template=template,
                code_language="python",
            ),
            timeout=self._timeout,
        )
        return SandboxAllocation(
            pod_ref=resp.pod_ref,
            ready=resp.ready,
            ready_eta_seconds=resp.ready_eta_seconds,
            wss_url=resp.gateway_wss_url,
        )

    def release(self, *, session_id: str) -> None:
        self._stub.Release(
            sandbox_pb2.ReleaseRequest(session_id=session_id),
            timeout=self._timeout,
        )


class LocalStubSandboxClient:
    """ponytail: Fallback stub when SANDBOX_ORCH_ADDR is unset or running in-memory tests."""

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
