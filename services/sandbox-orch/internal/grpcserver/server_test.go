package grpcserver

import (
	"context"
	"net"
	"os"
	"path/filepath"
	"testing"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials/insecure"
	"google.golang.org/grpc/status"
	"google.golang.org/grpc/test/bufconn"

	sandboxpb "github.com/10slowfingers/devkit/services/sandbox-orch/gen/sandboxpb"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/config"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/events"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/manager"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/runtime"
)

type fakeGRPCRunner struct{}

func (f *fakeGRPCRunner) StartSandbox(_ context.Context, spec runtime.ContainerSpec) (string, error) {
	return spec.Name, nil
}
func (f *fakeGRPCRunner) ExecInSandbox(_ context.Context, _ string, _ []string) (runtime.ExecResult, error) {
	return runtime.ExecResult{Stdout: "2 passed\n", ExitCode: 0}, nil
}
func (f *fakeGRPCRunner) StopSandbox(_ context.Context, _ string) error { return nil }
func (f *fakeGRPCRunner) RunCleanContainer(_ context.Context, _ runtime.ContainerSpec, _ []string) (runtime.ExecResult, error) {
	return runtime.ExecResult{Stdout: "4 passed in 0.08s\n", ExitCode: 0, DurationMs: 80}, nil
}

func repoScenariosDir(t *testing.T) string {
	t.Helper()
	wd, err := os.Getwd()
	if err != nil {
		t.Fatal(err)
	}
	return filepath.Clean(filepath.Join(wd, "..", "..", "..", "..", "scenarios"))
}

func TestSandboxServiceGRPCLifecycleAndUnimplementedPhase2RPCs(t *testing.T) {
	pub := events.NewInMemoryPublisher()
	cfg := config.Config{
		Runtime:       "runsc",
		GatewayWSSURL: "ws://localhost:8090",
		ScenariosDir:  repoScenariosDir(t),
		WorkspaceRoot: t.TempDir(),
		SandboxImage:  "devkit-sandbox-python:latest",
	}
	mgr := manager.NewManager(cfg, &fakeGRPCRunner{}, pub)

	lis := bufconn.Listen(1024 * 1024)
	srv := grpc.NewServer()
	sandboxpb.RegisterSandboxServiceServer(srv, NewServer(mgr))
	go func() {
		_ = srv.Serve(lis)
	}()
	t.Cleanup(srv.Stop)

	conn, err := grpc.NewClient(
		"passthrough:///bufnet",
		grpc.WithContextDialer(func(context.Context, string) (net.Conn, error) {
			return lis.Dial()
		}),
		grpc.WithTransportCredentials(insecure.NewCredentials()),
	)
	if err != nil {
		t.Fatalf("grpc dial failed: %v", err)
	}
	t.Cleanup(func() { _ = conn.Close() })

	client := sandboxpb.NewSandboxServiceClient(conn)
	ctx := context.Background()

	claimResp, err := client.Claim(ctx, &sandboxpb.ClaimRequest{
		SessionId:    "sess-grpc",
		Mode:         "coding",
		Template:     "coding-lru-cache-v1",
		CodeLanguage: "python",
	})
	if err != nil || !claimResp.Ready || claimResp.PodRef == "" {
		t.Fatalf("Claim failed: resp=%+v err=%v", claimResp, err)
	}

	stResp, err := client.GetStatus(ctx, &sandboxpb.GetStatusRequest{SessionId: "sess-grpc"})
	if err != nil || !stResp.Exists || !stResp.Ready {
		t.Fatalf("GetStatus failed: resp=%+v err=%v", stResp, err)
	}

	hiddenResp, err := client.RunHiddenTests(ctx, &sandboxpb.HiddenTestsRequest{
		SessionId:    "sess-grpc",
		Template:     "coding-lru-cache-v1",
		CodeLanguage: "python",
	})
	if err != nil || hiddenResp.Passed != 4 || hiddenResp.Failed != 0 || hiddenResp.ExitCode != 0 {
		t.Fatalf("RunHiddenTests failed: resp=%+v err=%v", hiddenResp, err)
	}

	relResp, err := client.Release(ctx, &sandboxpb.ReleaseRequest{SessionId: "sess-grpc"})
	if err != nil || !relResp.Released {
		t.Fatalf("Release failed: resp=%+v err=%v", relResp, err)
	}

	stAfter, err := client.GetStatus(ctx, &sandboxpb.GetStatusRequest{SessionId: "sess-grpc"})
	if err != nil || stAfter.Exists {
		t.Fatalf("expected Exists=false after release: resp=%+v err=%v", stAfter, err)
	}

	// Phase 2 RPCs return Unimplemented
	_, err = client.InjectFault(ctx, &sandboxpb.InjectFaultRequest{SessionId: "sess-grpc", FaultScript: "x.sh"})
	if status.Code(err) != codes.Unimplemented {
		t.Fatalf("expected Unimplemented for InjectFault, got %v", err)
	}

	_, err = client.VerifySlo(ctx, &sandboxpb.VerifySloRequest{SessionId: "sess-grpc"})
	if status.Code(err) != codes.Unimplemented {
		t.Fatalf("expected Unimplemented for VerifySlo, got %v", err)
	}
}
