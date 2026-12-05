package gateway

import (
	"context"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
	"time"

	"github.com/gorilla/websocket"

	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/config"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/events"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/manager"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/runtime"
)

type fakeWSSRunner struct{}

func (f *fakeWSSRunner) StartSandbox(_ context.Context, spec runtime.ContainerSpec) (string, error) {
	return spec.Name, nil
}

func (f *fakeWSSRunner) ExecInSandbox(_ context.Context, _ string, _ []string) (runtime.ExecResult, error) {
	return runtime.ExecResult{
		Stdout:     "2 passed in 0.04s\n",
		Stderr:     "",
		ExitCode:   0,
		DurationMs: 40,
	}, nil
}

func (f *fakeWSSRunner) StopSandbox(_ context.Context, _ string) error { return nil }

func (f *fakeWSSRunner) RunCleanContainer(_ context.Context, _ runtime.ContainerSpec, _ []string) (runtime.ExecResult, error) {
	return runtime.ExecResult{Stdout: "4 passed in 0.1s\n", ExitCode: 0, DurationMs: 100}, nil
}

func repoScenarios(t *testing.T) string {
	t.Helper()
	wd, err := os.Getwd()
	if err != nil {
		t.Fatal(err)
	}
	return filepath.Clean(filepath.Join(wd, "..", "..", "..", "..", "scenarios"))
}

func TestGatewayWSSEndpointsAndSequentialEvents(t *testing.T) {
	secret := "test_gateway_secret_at_least_32_chars"
	pub := events.NewInMemoryPublisher()
	cfg := config.Config{
		Runtime:          "runsc",
		GatewayJWTSecret: secret,
		GatewayWSSURL:    "ws://localhost:8090",
		ScenariosDir:     repoScenarios(t),
		WorkspaceRoot:    t.TempDir(),
		SandboxImage:     "devkit-sandbox-python:latest",
	}
	mgr := manager.NewManager(cfg, &fakeWSSRunner{}, pub)
	ctx := context.Background()
	if _, err := mgr.Claim(ctx, "sess-gw", "coding", "coding-lru-cache-v1", "python"); err != nil {
		t.Fatal(err)
	}

	srv := httptest.NewServer(NewServer(mgr, secret).Handler())
	defer srv.Close()

	// Health check
	res, err := http.Get(srv.URL + "/healthz")
	if err != nil || res.StatusCode != http.StatusOK {
		t.Fatalf("expected 200 /healthz, got err=%v status=%v", err, res)
	}

	wsBase := "ws" + strings.TrimPrefix(srv.URL, "http")

	// Missing token -> 401
	_, unauthResp, err := websocket.DefaultDialer.Dial(wsBase+"/ws/sessions/sess-gw/fs", nil)
	if err == nil || unauthResp == nil || unauthResp.StatusCode != http.StatusUnauthorized {
		t.Fatalf("expected 401 without token, got err=%v resp=%v", err, unauthResp)
	}

	token := signTestToken(t, secret, "sess-gw", []string{"pty", "fs", "tests"}, time.Now().Add(15*time.Minute))
	headers := http.Header{"Authorization": []string{"Bearer " + token}}

	// 1. /fs channel: list, write valid, reject traversal
	fsConn, _, err := websocket.DefaultDialer.Dial(wsBase+"/ws/sessions/sess-gw/fs", headers)
	if err != nil {
		t.Fatalf("dial /fs failed: %v", err)
	}
	defer fsConn.Close()

	if err := fsConn.WriteJSON(map[string]any{"action": "list"}); err != nil {
		t.Fatal(err)
	}
	var listResp struct {
		OK    bool     `json:"ok"`
		Files []string `json:"files"`
	}
	if err := fsConn.ReadJSON(&listResp); err != nil || !listResp.OK || !slices.Contains(listResp.Files, "solution.py") {
		t.Fatalf("unexpected /fs list resp: %+v err=%v", listResp, err)
	}

	if err := fsConn.WriteJSON(map[string]any{"action": "write", "path": "solution.py", "content": "# updated\n"}); err != nil {
		t.Fatal(err)
	}
	var writeResp map[string]any
	if err := fsConn.ReadJSON(&writeResp); err != nil || writeResp["ok"] != true {
		t.Fatalf("unexpected /fs write resp: %+v err=%v", writeResp, err)
	}

	if err := fsConn.WriteJSON(map[string]any{"action": "write", "path": "../evil.py", "content": "x"}); err != nil {
		t.Fatal(err)
	}
	var errResp map[string]any
	if err := fsConn.ReadJSON(&errResp); err != nil || errResp["ok"] != false {
		t.Fatalf("expected error on path traversal, got: %+v err=%v", errResp, err)
	}

	// 2. /tests channel (also test ?token= query param compatibility for browser WebSockets)
	testsConn, _, err := websocket.DefaultDialer.Dial(wsBase+"/ws/sessions/sess-gw/tests?token="+token, nil)
	if err != nil {
		t.Fatalf("dial /tests failed: %v", err)
	}
	defer testsConn.Close()

	if err := testsConn.WriteJSON(map[string]any{"action": "run"}); err != nil {
		t.Fatal(err)
	}
	var testResp struct {
		OK     bool `json:"ok"`
		Passed int  `json:"passed"`
		Failed int  `json:"failed"`
	}
	if err := testsConn.ReadJSON(&testResp); err != nil || !testResp.OK || testResp.Passed != 2 {
		t.Fatalf("unexpected /tests resp: %+v err=%v", testResp, err)
	}

	// 3. /pty channel
	ptyConn, _, err := websocket.DefaultDialer.Dial(wsBase+"/ws/sessions/sess-gw/pty", headers)
	if err != nil {
		t.Fatalf("dial /pty failed: %v", err)
	}
	defer ptyConn.Close()

	if err := ptyConn.WriteJSON(map[string]any{"cmd": "pytest -q"}); err != nil {
		t.Fatal(err)
	}
	var ptyResp struct {
		OK       bool   `json:"ok"`
		ExitCode int    `json:"exit_code"`
		Stdout   string `json:"stdout"`
	}
	if err := ptyConn.ReadJSON(&ptyResp); err != nil || !ptyResp.OK || ptyResp.ExitCode != 0 {
		t.Fatalf("unexpected /pty resp: %+v err=%v", ptyResp, err)
	}

	// Verify monotonic seq 1, 2, 3 and server-authoritative source="sandbox"
	evts, err := pub.ReadAll(ctx, "sess-gw")
	if err != nil {
		t.Fatal(err)
	}
	if len(evts) != 3 {
		t.Fatalf("expected 3 events, got %d: %+v", len(evts), evts)
	}
	for i, ev := range evts {
		if ev.Seq != int64(i+1) || ev.Source != "sandbox" {
			t.Fatalf("event %d invalid seq/source: %+v", i, ev)
		}
	}
	if evts[0].Type != "code_diff" || evts[1].Type != "test_run" || evts[2].Type != "terminal_cmd" {
		t.Fatalf("unexpected event types: %+v", evts)
	}
}
