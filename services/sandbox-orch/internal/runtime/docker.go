package runtime

import (
	"bytes"
	"context"
	"fmt"
	"io"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"time"
)

// ContainerSpec describes an isolated gVisor/Docker sandbox container.
type ContainerSpec struct {
	Name         string
	Image        string
	Runtime      string
	WorkspaceDir string
}

// ExecResult holds stdout, stderr, exit code, and elapsed runtime of a sandbox command.
type ExecResult struct {
	Stdout     string
	Stderr     string
	ExitCode   int
	DurationMs int64
}

// Runner abstracts container execution so unit tests can use a deterministic fake.
type Runner interface {
	StartSandbox(ctx context.Context, spec ContainerSpec) (string, error)
	ExecInSandbox(ctx context.Context, containerRef string, cmd []string) (ExecResult, error)
	StopSandbox(ctx context.Context, containerRef string) error
	RunCleanContainer(ctx context.Context, spec ContainerSpec, cmd []string) (ExecResult, error)
}

// BuildContainerRunArgs builds docker run flags enforcing strict isolation and resource limits.
func BuildContainerRunArgs(spec ContainerSpec) []string {
	rt := spec.Runtime
	if rt == "" {
		rt = "runsc"
	}
	args := []string{
		"run",
		"-d",
		"--name", spec.Name,
		"--runtime=" + rt,
		"--network=none",
		"--cap-drop=ALL",
		"--security-opt=no-new-privileges",
		"--cpus=1",
		"--memory=512m",
		"--pids-limit=128",
		"-v", spec.WorkspaceDir + ":/workspace:rw",
		"-w", "/workspace",
		spec.Image,
		"sleep", "infinity",
	}
	return args
}

// BuildCleanRunArgs builds docker run flags for one-shot isolated hidden test execution.
func BuildCleanRunArgs(spec ContainerSpec, cmd []string) []string {
	rt := spec.Runtime
	if rt == "" {
		rt = "runsc"
	}
	args := []string{
		"run",
		"--rm",
		"--runtime=" + rt,
		"--network=none",
		"--cap-drop=ALL",
		"--security-opt=no-new-privileges",
		"--cpus=1",
		"--memory=512m",
		"--pids-limit=128",
		"-v", spec.WorkspaceDir + ":/workspace:ro",
		"-w", "/workspace",
		spec.Image,
	}
	return append(args, cmd...)
}

// PrepareIsolatedHiddenTestDir copies candidate workspace files and hidden tests into a fresh temp directory.
func PrepareIsolatedHiddenTestDir(workspaceDir, hiddenTestsDir string) (string, func(), error) {
	tmpDir, err := os.MkdirTemp("", "devkit-hidden-*")
	if err != nil {
		return "", nil, fmt.Errorf("create hidden test temp dir: %w", err)
	}
	cleanup := func() {
		_ = os.RemoveAll(tmpDir)
	}

	if err := CopyDir(workspaceDir, tmpDir); err != nil {
		cleanup()
		return "", nil, fmt.Errorf("copy candidate workspace: %w", err)
	}
	if err := CopyDir(hiddenTestsDir, tmpDir); err != nil {
		cleanup()
		return "", nil, fmt.Errorf("copy hidden tests: %w", err)
	}
	return tmpDir, cleanup, nil
}

// CopyDir recursively copies files from src into dst.
func CopyDir(src, dst string) error {
	return filepath.WalkDir(src, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		rel, err := filepath.Rel(src, path)
		if err != nil {
			return err
		}
		target := filepath.Join(dst, rel)
		if d.IsDir() {
			return os.MkdirAll(target, 0o755)
		}
		return copyFile(path, target)
	})
}

func copyFile(src, dst string) error {
	if err := os.MkdirAll(filepath.Dir(dst), 0o755); err != nil {
		return err
	}
	in, err := os.Open(src)
	if err != nil {
		return err
	}
	defer in.Close()

	out, err := os.Create(dst)
	if err != nil {
		return err
	}
	defer out.Close()

	_, err = io.Copy(out, in)
	return err
}

// DockerRunner invokes the local Docker CLI with gVisor (runsc) isolation.
type DockerRunner struct {
	Runtime string
}

func (d *DockerRunner) StartSandbox(ctx context.Context, spec ContainerSpec) (string, error) {
	if spec.Runtime == "" {
		spec.Runtime = d.Runtime
	}
	args := BuildContainerRunArgs(spec)
	res, err := runCommand(ctx, "docker", args...)
	if err != nil || res.ExitCode != 0 {
		return "", fmt.Errorf("docker start sandbox (exit=%d): %s %v", res.ExitCode, res.Stderr, err)
	}
	return spec.Name, nil
}

func (d *DockerRunner) ExecInSandbox(ctx context.Context, containerRef string, cmd []string) (ExecResult, error) {
	args := append([]string{"exec", containerRef}, cmd...)
	return runCommand(ctx, "docker", args...)
}

func (d *DockerRunner) StopSandbox(ctx context.Context, containerRef string) error {
	if containerRef == "" || containerRef == "none" {
		return nil
	}
	_, err := runCommand(ctx, "docker", "rm", "-f", containerRef)
	return err
}

func (d *DockerRunner) RunCleanContainer(ctx context.Context, spec ContainerSpec, cmd []string) (ExecResult, error) {
	if spec.Runtime == "" {
		spec.Runtime = d.Runtime
	}
	args := BuildCleanRunArgs(spec, cmd)
	return runCommand(ctx, "docker", args...)
}

func runCommand(ctx context.Context, name string, args ...string) (ExecResult, error) {
	start := time.Now()
	cmd := exec.CommandContext(ctx, name, args...)
	var stdout, stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	err := cmd.Run()
	exitCode := 0
	if err != nil {
		if exitErr, ok := err.(*exec.ExitError); ok {
			exitCode = exitErr.ExitCode()
			err = nil
		}
	}
	return ExecResult{
		Stdout:     stdout.String(),
		Stderr:     stderr.String(),
		ExitCode:   exitCode,
		DurationMs: time.Since(start).Milliseconds(),
	}, err
}
