from concurrent.futures import ThreadPoolExecutor

import grpc

from devkit_api.sandbox_client import GrpcSandboxClient
from devkit_api.sandboxpb import sandbox_pb2, sandbox_pb2_grpc


class _Servicer(sandbox_pb2_grpc.SandboxServiceServicer):
    def __init__(self) -> None:
        self.claimed: list[str] = []
        self.released: list[str] = []

    def Claim(self, request, context):
        self.claimed.append(request.session_id)
        return sandbox_pb2.ClaimResponse(
            pod_ref=f"gvisor-{request.session_id}",
            ready=True,
            ready_eta_seconds=0,
            gateway_wss_url=f"ws://localhost:8090/ws/sessions/{request.session_id}",
        )

    def Release(self, request, context):
        self.released.append(request.session_id)
        return sandbox_pb2.ReleaseResponse(released=True)


def test_grpc_sandbox_client_claims_and_releases() -> None:
    servicer = _Servicer()
    server = grpc.server(ThreadPoolExecutor(max_workers=2))
    sandbox_pb2_grpc.add_SandboxServiceServicer_to_server(servicer, server)
    port = server.add_insecure_port("127.0.0.1:0")
    server.start()
    try:
        client = GrpcSandboxClient(target=f"127.0.0.1:{port}")
        alloc = client.provision_or_claim(
            session_id="sess-py-1",
            mode="coding",
            template="coding-lru-cache-v1",
        )
        assert alloc.pod_ref == "gvisor-sess-py-1"
        assert alloc.ready is True
        assert alloc.wss_url == "ws://localhost:8090/ws/sessions/sess-py-1"

        client.release(session_id="sess-py-1")
        assert servicer.claimed == ["sess-py-1"]
        assert servicer.released == ["sess-py-1"]
    finally:
        server.stop(grace=0)
