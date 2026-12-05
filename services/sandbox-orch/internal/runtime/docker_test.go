package runtime

import (
	"os"
	"path/filepath"
	"slices"
	"testing"
)

func TestBuildContainerRunArgsUsesRunscAndStrictIsolation(t *testing.T) {
	args := BuildContainerRunArgs(ContainerSpec{
		Name:         "devkit-sb-1",
		Image:        "devkit-sandbox-python:latest",
		Runtime:      "",
		WorkspaceDir: "/tmp/ws-1",
	})

	mustContain := []string{
		"--runtime=runsc",
		"--network=none",
		"--cap-drop=ALL",
		"--security-opt=no-new-privileges",
		"--cpus=1",
		"--memory=512m",
		"--pids-limit=128",
	}
	for _, flag := range mustContain {
		if !slices.Contains(args, flag) {
			t.Fatalf("expected args %v to contain %q", args, flag)
		}
	}
}

func TestBuildContainerRunArgsPreservesIsolationEvenWithDevRuncOverride(t *testing.T) {
	args := BuildContainerRunArgs(ContainerSpec{
		Name:         "devkit-sb-2",
		Image:        "devkit-sandbox-python:latest",
		Runtime:      "runc",
		WorkspaceDir: "/tmp/ws-2",
	})

	mustContain := []string{
		"--runtime=runc",
		"--network=none",
		"--cap-drop=ALL",
		"--security-opt=no-new-privileges",
		"--cpus=1",
		"--memory=512m",
		"--pids-limit=128",
	}
	for _, flag := range mustContain {
		if !slices.Contains(args, flag) {
			t.Fatalf("expected args %v to contain %q", args, flag)
		}
	}
}

func TestPrepareIsolatedHiddenTestDirDoesNotPolluteCandidateWorkspace(t *testing.T) {
	candidateWS := t.TempDir()
	hiddenSrc := t.TempDir()

	if err := os.WriteFile(filepath.Join(candidateWS, "solution.py"), []byte("class LRUCache: pass\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(hiddenSrc, "test_hidden.py"), []byte("def test_secret(): assert True\n"), 0o644); err != nil {
		t.Fatal(err)
	}

	isolatedDir, cleanup, err := PrepareIsolatedHiddenTestDir(candidateWS, hiddenSrc)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	defer cleanup()

	if isolatedDir == candidateWS {
		t.Fatalf("isolatedDir must be a separate directory from candidateWS")
	}
	if _, err := os.Stat(filepath.Join(isolatedDir, "solution.py")); err != nil {
		t.Fatalf("expected candidate solution in isolated dir: %v", err)
	}
	if _, err := os.Stat(filepath.Join(isolatedDir, "test_hidden.py")); err != nil {
		t.Fatalf("expected hidden test in isolated dir: %v", err)
	}
	if _, err := os.Stat(filepath.Join(candidateWS, "test_hidden.py")); !os.IsNotExist(err) {
		t.Fatalf("candidate workspace must NEVER receive hidden tests")
	}
}
