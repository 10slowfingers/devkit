package manager

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"sync"

	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/config"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/events"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/runtime"
)

var (
	ErrSessionNotFound = errors.New("session not found")
	ErrInvalidPath     = errors.New("invalid workspace path")
	passedRe           = regexp.MustCompile(`(\d+)\s+passed`)
	failedRe           = regexp.MustCompile(`(\d+)\s+failed`)
)

// Allocation describes a provisioned or claimed sandbox for a session.
type Allocation struct {
	PodRef          string
	Ready           bool
	ReadyETASeconds int32
	GatewayWSSURL   string
}

// SessionStatus summarizes current sandbox readiness.
type SessionStatus struct {
	Exists          bool
	Ready           bool
	PodRef          string
	ReadyETASeconds int32
}

// TestSummary captures server-authoritative test run metrics.
type TestSummary struct {
	Passed        int32  `json:"passed"`
	Failed        int32  `json:"failed"`
	ExitCode      int32  `json:"exit_code"`
	DurationMs    int64  `json:"duration_ms"`
	OutputExcerpt string `json:"output_excerpt"`
}

type sessionState struct {
	id           string
	mode         string
	template     string
	codeLanguage string
	workspaceDir string
	podRef       string
	ready        bool
}

// Manager coordinates sandbox lifecycle, workspace I/O, isolated hidden tests, and events.
type Manager struct {
	cfg    config.Config
	runner runtime.Runner
	pub    events.Publisher

	mu       sync.RWMutex
	sessions map[string]*sessionState
}

// NewManager creates a Manager.
func NewManager(cfg config.Config, runner runtime.Runner, pub events.Publisher) *Manager {
	return &Manager{
		cfg:      cfg,
		runner:   runner,
		pub:      pub,
		sessions: make(map[string]*sessionState),
	}
}

func (m *Manager) Claim(ctx context.Context, sessionID, mode, template, codeLang string) (Allocation, error) {
	if codeLang == "" {
		codeLang = "python"
	}
	wssURL := strings.TrimRight(m.cfg.GatewayWSSURL, "/") + "/ws/sessions/" + sessionID

	if mode == "behavioral" {
		m.mu.Lock()
		m.sessions[sessionID] = &sessionState{
			id:           sessionID,
			mode:         mode,
			template:     template,
			codeLanguage: codeLang,
			podRef:       "none",
			ready:        true,
		}
		m.mu.Unlock()
		return Allocation{PodRef: "none", Ready: true, GatewayWSSURL: wssURL}, nil
	}

	wsDir := filepath.Join(m.cfg.WorkspaceRoot, sessionID)
	if err := os.MkdirAll(wsDir, 0o755); err != nil {
		return Allocation{}, fmt.Errorf("create workspace dir: %w", err)
	}

	starterDir := filepath.Join(m.cfg.ScenariosDir, template, "starter", codeLang)
	if info, err := os.Stat(starterDir); err == nil && info.IsDir() {
		if err := runtime.CopyDir(starterDir, wsDir); err != nil {
			return Allocation{}, fmt.Errorf("copy starter files: %w", err)
		}
	}

	shortID := sessionID
	if len(shortID) > 12 {
		shortID = shortID[:12]
	}
	spec := runtime.ContainerSpec{
		Name:         "devkit-sb-" + shortID,
		Image:        m.cfg.SandboxImage,
		Runtime:      m.cfg.Runtime,
		WorkspaceDir: wsDir,
	}
	podRef, err := m.runner.StartSandbox(ctx, spec)
	if err != nil {
		_ = os.RemoveAll(wsDir)
		return Allocation{}, err
	}

	m.mu.Lock()
	m.sessions[sessionID] = &sessionState{
		id:           sessionID,
		mode:         mode,
		template:     template,
		codeLanguage: codeLang,
		workspaceDir: wsDir,
		podRef:       podRef,
		ready:        true,
	}
	m.mu.Unlock()

	return Allocation{PodRef: podRef, Ready: true, GatewayWSSURL: wssURL}, nil
}

func (m *Manager) GetStatus(sessionID string) SessionStatus {
	m.mu.RLock()
	defer m.mu.RUnlock()

	st, ok := m.sessions[sessionID]
	if !ok {
		return SessionStatus{Exists: false}
	}
	return SessionStatus{
		Exists: true,
		Ready:  st.ready,
		PodRef: st.podRef,
	}
}

func (m *Manager) Release(ctx context.Context, sessionID string) (bool, error) {
	m.mu.Lock()
	st, ok := m.sessions[sessionID]
	if ok {
		delete(m.sessions, sessionID)
	}
	m.mu.Unlock()

	if !ok {
		return false, nil
	}
	if err := m.runner.StopSandbox(ctx, st.podRef); err != nil {
		return false, err
	}
	if st.workspaceDir != "" {
		_ = os.RemoveAll(st.workspaceDir)
	}
	return true, nil
}

func (m *Manager) getSession(sessionID string) (*sessionState, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()

	st, ok := m.sessions[sessionID]
	if !ok {
		return nil, ErrSessionNotFound
	}
	return st, nil
}

func resolveSafePath(workspaceDir, relPath string) (string, error) {
	if relPath == "" || filepath.IsAbs(relPath) {
		return "", ErrInvalidPath
	}
	base := filepath.Clean(workspaceDir)
	target := filepath.Clean(filepath.Join(base, relPath))
	rel, err := filepath.Rel(base, target)
	if err != nil || rel == "." || rel == ".." || strings.HasPrefix(rel, ".."+string(filepath.Separator)) {
		return "", ErrInvalidPath
	}
	return target, nil
}

func (m *Manager) ListFiles(sessionID string) ([]string, error) {
	st, err := m.getSession(sessionID)
	if err != nil {
		return nil, err
	}
	var files []string
	err = filepath.WalkDir(st.workspaceDir, func(path string, d fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if d.IsDir() {
			return nil
		}
		rel, relErr := filepath.Rel(st.workspaceDir, path)
		if relErr == nil {
			files = append(files, filepath.ToSlash(rel))
		}
		return nil
	})
	sort.Strings(files)
	return files, err
}

func (m *Manager) ReadFile(sessionID, relPath string) (string, error) {
	st, err := m.getSession(sessionID)
	if err != nil {
		return "", err
	}
	target, err := resolveSafePath(st.workspaceDir, relPath)
	if err != nil {
		return "", err
	}
	raw, err := os.ReadFile(target)
	if err != nil {
		return "", err
	}
	return string(raw), nil
}

func (m *Manager) WriteFile(ctx context.Context, sessionID, relPath, content string) error {
	st, err := m.getSession(sessionID)
	if err != nil {
		return err
	}
	target, err := resolveSafePath(st.workspaceDir, relPath)
	if err != nil {
		return err
	}
	if err := os.MkdirAll(filepath.Dir(target), 0o755); err != nil {
		return err
	}
	if err := os.WriteFile(target, []byte(content), 0o644); err != nil {
		return err
	}
	_, err = m.pub.Publish(ctx, sessionID, "code_diff", map[string]any{
		"file":       filepath.ToSlash(relPath),
		"byte_count": len(content),
		"line_count": strings.Count(content, "\n") + 1,
	})
	return err
}

func (m *Manager) CreateSnapshot(ctx context.Context, sessionID string) (string, error) {
	st, err := m.getSession(sessionID)
	if err != nil {
		return "", err
	}
	files, err := m.ListFiles(sessionID)
	if err != nil {
		return "", err
	}
	h := sha256.New()
	for _, rel := range files {
		raw, readErr := os.ReadFile(filepath.Join(st.workspaceDir, rel))
		if readErr != nil {
			return "", readErr
		}
		h.Write([]byte(rel))
		h.Write([]byte{0})
		h.Write(raw)
		h.Write([]byte{0})
	}
	digest := hex.EncodeToString(h.Sum(nil))
	if _, err := m.pub.Publish(ctx, sessionID, "code_snapshot", map[string]any{
		"sha256":     digest,
		"file_count": len(files),
	}); err != nil {
		return "", err
	}
	return digest, nil
}

func (m *Manager) RunPublicTests(ctx context.Context, sessionID string) (TestSummary, error) {
	st, err := m.getSession(sessionID)
	if err != nil {
		return TestSummary{}, err
	}
	cmd := publicTestCommand(st.codeLanguage)
	res, err := m.runner.ExecInSandbox(ctx, st.podRef, cmd)
	if err != nil {
		return TestSummary{}, err
	}
	return m.publishTestRun(ctx, sessionID, "public", res)
}

func (m *Manager) RunHiddenTests(ctx context.Context, sessionID, template, codeLang string) (TestSummary, error) {
	st, err := m.getSession(sessionID)
	if err != nil {
		return TestSummary{}, err
	}
	if template == "" {
		template = st.template
	}
	if codeLang == "" {
		codeLang = st.codeLanguage
	}
	hiddenDir := filepath.Join(m.cfg.ScenariosDir, template, "hidden_tests", codeLang)
	isolatedDir, cleanup, err := runtime.PrepareIsolatedHiddenTestDir(st.workspaceDir, hiddenDir)
	if err != nil {
		return TestSummary{}, err
	}
	defer cleanup()

	res, err := m.runner.RunCleanContainer(ctx, runtime.ContainerSpec{
		Image:        m.cfg.SandboxImage,
		Runtime:      m.cfg.Runtime,
		WorkspaceDir: isolatedDir,
	}, publicTestCommand(codeLang))
	if err != nil {
		return TestSummary{}, err
	}
	return m.publishTestRun(ctx, sessionID, "hidden", res)
}

func (m *Manager) ExecCommand(ctx context.Context, sessionID, command string) (runtime.ExecResult, error) {
	st, err := m.getSession(sessionID)
	if err != nil {
		return runtime.ExecResult{}, err
	}
	res, err := m.runner.ExecInSandbox(ctx, st.podRef, []string{"sh", "-c", command})
	if err != nil {
		return runtime.ExecResult{}, err
	}
	_, pubErr := m.pub.Publish(ctx, sessionID, "terminal_cmd", map[string]any{
		"cmd":            command,
		"exit_code":      res.ExitCode,
		"stdout_excerpt": truncateText(res.Stdout, 2000),
		"stderr_excerpt": truncateText(res.Stderr, 2000),
	})
	return res, pubErr
}

func (m *Manager) publishTestRun(ctx context.Context, sessionID, suite string, res runtime.ExecResult) (TestSummary, error) {
	passed, failed := parsePytestCounts(res.Stdout + "\n" + res.Stderr)
	excerpt := truncateText(strings.TrimSpace(res.Stderr+"\n"+res.Stdout), 2000)
	summary := TestSummary{
		Passed:        passed,
		Failed:        failed,
		ExitCode:      int32(res.ExitCode),
		DurationMs:    res.DurationMs,
		OutputExcerpt: excerpt,
	}
	_, err := m.pub.Publish(ctx, sessionID, "test_run", map[string]any{
		"suite":          suite,
		"passed":         summary.Passed,
		"failed":         summary.Failed,
		"exit_code":      summary.ExitCode,
		"duration_ms":    summary.DurationMs,
		"stderr_excerpt": summary.OutputExcerpt,
	})
	return summary, err
}

func publicTestCommand(codeLang string) []string {
	if codeLang == "typescript" {
		return []string{"node", "--test"}
	}
	return []string{"pytest", "-q"}
}

func parsePytestCounts(output string) (int32, int32) {
	var passed, failed int32
	if m := passedRe.FindStringSubmatch(output); len(m) == 2 {
		if n, err := strconv.Atoi(m[1]); err == nil {
			passed = int32(n)
		}
	}
	if m := failedRe.FindStringSubmatch(output); len(m) == 2 {
		if n, err := strconv.Atoi(m[1]); err == nil {
			failed = int32(n)
		}
	}
	return passed, failed
}

func truncateText(s string, maxLen int) string {
	if len(s) <= maxLen {
		return s
	}
	return s[:maxLen]
}
