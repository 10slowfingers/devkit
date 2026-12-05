package manager

import (
	"context"
	"os"
	"path/filepath"
	"slices"
	"testing"

	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/config"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/events"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/runtime"
)

type fakeRunner struct {
	startedSpecs []runtime.ContainerSpec
	execCmds     [][]string
	cleanCmds    [][]string
	cleanSpecs   []runtime.ContainerSpec
	stoppedRefs  []string
	execResult   runtime.ExecResult
	cleanResult  runtime.ExecResult
}

func (f *fakeRunner) StartSandbox(_ context.Context, spec runtime.ContainerSpec) (string, error) {
	f.startedSpecs = append(f.startedSpecs, spec)
	return spec.Name, nil
}

func (f *fakeRunner) ExecInSandbox(_ context.Context, _ string, cmd []string) (runtime.ExecResult, error) {
	f.execCmds = append(f.execCmds, cmd)
	return f.execResult, nil
}

func (f *fakeRunner) StopSandbox(_ context.Context, ref string) error {
	f.stoppedRefs = append(f.stoppedRefs, ref)
	return nil
}

func (f *fakeRunner) RunCleanContainer(_ context.Context, spec runtime.ContainerSpec, cmd []string) (runtime.ExecResult, error) {
	f.cleanSpecs = append(f.cleanSpecs, spec)
	f.cleanCmds = append(f.cleanCmds, cmd)
	return f.cleanResult, nil
}

func repoScenariosDir(t *testing.T) string {
	t.Helper()
	wd, err := os.Getwd()
	if err != nil {
		t.Fatal(err)
	}
	return filepath.Clean(filepath.Join(wd, "..", "..", "..", "..", "scenarios"))
}

func newTestManager(t *testing.T, runner runtime.Runner) (*Manager, *events.InMemoryPublisher) {
	t.Helper()
	pub := events.NewInMemoryPublisher()
	cfg := config.Config{
		Runtime:       "runsc",
		GatewayWSSURL: "ws://localhost:8090",
		ScenariosDir:  repoScenariosDir(t),
		WorkspaceRoot: t.TempDir(),
		SandboxImage:  "devkit-sandbox-python:latest",
	}
	return NewManager(cfg, runner, pub), pub
}

func TestClaimCopiesOnlyStarterAndNeverHiddenTests(t *testing.T) {
	runner := &fakeRunner{}
	mgr, _ := newTestManager(t, runner)
	ctx := context.Background()

	alloc, err := mgr.Claim(ctx, "sess-1", "coding", "coding-lru-cache-v1", "python")
	if err != nil {
		t.Fatalf("claim failed: %v", err)
	}
	if !alloc.Ready || alloc.PodRef == "" || alloc.PodRef == "none" {
		t.Fatalf("expected active pod ref, got %+v", alloc)
	}

	files, err := mgr.ListFiles("sess-1")
	if err != nil {
		t.Fatalf("list files failed: %v", err)
	}
	if !slices.Contains(files, "solution.py") || !slices.Contains(files, "test_public.py") {
		t.Fatalf("expected starter files, got %v", files)
	}
	if slices.Contains(files, "test_hidden.py") || slices.Contains(files, "coding-lru-cache-v1.md") {
		t.Fatalf("hidden tests or solutions leaked into candidate workspace: %v", files)
	}
}

func TestWriteFilePublishesCodeDiffAndRejectsPathTraversal(t *testing.T) {
	runner := &fakeRunner{}
	mgr, pub := newTestManager(t, runner)
	ctx := context.Background()

	if _, err := mgr.Claim(ctx, "sess-2", "coding", "coding-lru-cache-v1", "python"); err != nil {
		t.Fatal(err)
	}

	if err := mgr.WriteFile(ctx, "sess-2", "solution.py", "class LRUCache:\n    pass\n"); err != nil {
		t.Fatalf("write failed: %v", err)
	}
	got, err := mgr.ReadFile("sess-2", "solution.py")
	if err != nil || got != "class LRUCache:\n    pass\n" {
		t.Fatalf("read mismatch: %q, err=%v", got, err)
	}

	badPaths := []string{"../secret.txt", "/etc/passwd", "sub/../../escape.py"}
	for _, p := range badPaths {
		if err := mgr.WriteFile(ctx, "sess-2", p, "evil"); err == nil {
			t.Fatalf("expected path traversal rejection for %q", p)
		}
		if _, err := mgr.ReadFile("sess-2", p); err == nil {
			t.Fatalf("expected path traversal read rejection for %q", p)
		}
	}

	evts, err := pub.ReadAll(ctx, "sess-2")
	if err != nil {
		t.Fatal(err)
	}
	if len(evts) != 1 || evts[0].Type != "code_diff" || evts[0].Seq != 1 || evts[0].Source != "sandbox" {
		t.Fatalf("expected single code_diff event, got %+v", evts)
	}
}

func TestSnapshotPublicTestsTerminalAndHiddenTestsLifecycle(t *testing.T) {
	runner := &fakeRunner{
		execResult: runtime.ExecResult{
			Stdout:     "2 passed, 1 failed in 0.05s\n",
			Stderr:     "AssertionError: eviction order",
			ExitCode:   1,
			DurationMs: 50,
		},
		cleanResult: runtime.ExecResult{
			Stdout:     "4 passed in 0.12s\n",
			Stderr:     "",
			ExitCode:   0,
			DurationMs: 120,
		},
	}
	mgr, pub := newTestManager(t, runner)
	ctx := context.Background()

	if _, err := mgr.Claim(ctx, "sess-3", "coding", "coding-lru-cache-v1", "python"); err != nil {
		t.Fatal(err)
	}

	sha, err := mgr.CreateSnapshot(ctx, "sess-3")
	if err != nil || sha == "" {
		t.Fatalf("snapshot failed: sha=%q err=%v", sha, err)
	}

	pubRes, err := mgr.RunPublicTests(ctx, "sess-3")
	if err != nil {
		t.Fatalf("public tests failed: %v", err)
	}
	if pubRes.Passed != 2 || pubRes.Failed != 1 || pubRes.ExitCode != 1 {
		t.Fatalf("unexpected public test counts: %+v", pubRes)
	}

	termRes, err := mgr.ExecCommand(ctx, "sess-3", "pytest -q")
	if err != nil {
		t.Fatalf("exec command failed: %v", err)
	}
	if termRes.ExitCode != 1 {
		t.Fatalf("unexpected exit code: %+v", termRes)
	}

	hiddenRes, err := mgr.RunHiddenTests(ctx, "sess-3", "coding-lru-cache-v1", "python")
	if err != nil {
		t.Fatalf("hidden tests failed: %v", err)
	}
	if hiddenRes.Passed != 4 || hiddenRes.Failed != 0 || hiddenRes.ExitCode != 0 {
		t.Fatalf("unexpected hidden test result: %+v", hiddenRes)
	}
	if len(runner.cleanSpecs) != 1 {
		t.Fatalf("expected clean container run for hidden tests")
	}

	// Candidate workspace still has no hidden test files
	files, _ := mgr.ListFiles("sess-3")
	if slices.Contains(files, "test_hidden.py") {
		t.Fatalf("candidate workspace contaminated by hidden tests")
	}

	evts, _ := pub.ReadAll(ctx, "sess-3")
	if len(evts) != 4 {
		t.Fatalf("expected 4 events (snapshot, public test, terminal, hidden test), got %d", len(evts))
	}
	if evts[0].Type != "code_snapshot" || evts[1].Type != "test_run" || evts[2].Type != "terminal_cmd" || evts[3].Type != "test_run" {
		t.Fatalf("unexpected event sequence: %+v", evts)
	}

	released, err := mgr.Release(ctx, "sess-3")
	if err != nil || !released {
		t.Fatalf("release failed: released=%v err=%v", released, err)
	}
	status := mgr.GetStatus("sess-3")
	if status.Exists {
		t.Fatalf("expected session to be removed after release")
	}
}
