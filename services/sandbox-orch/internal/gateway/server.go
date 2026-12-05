package gateway

import (
	"encoding/json"
	"net/http"
	"strings"

	"github.com/gorilla/websocket"

	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/manager"
)

var wsUpgrader = websocket.Upgrader{
	// ponytail: Tighten Origin allowlist when apps/web origin config is wired in Slice 4.
	CheckOrigin: func(_ *http.Request) bool { return true },
}

// Server exposes health and JWT-authenticated WebSocket channels for candidate workspaces.
type Server struct {
	mgr    *manager.Manager
	secret string
}

// NewServer constructs a Gateway Server.
func NewServer(mgr *manager.Manager, jwtSecret string) *Server {
	return &Server{mgr: mgr, secret: jwtSecret}
}

// Handler returns the HTTP/WSS ServeMux.
func (s *Server) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write([]byte(`{"status":"ok"}`))
	})
	mux.HandleFunc("GET /ws/sessions/{id}/{channel}", s.handleWS)
	return mux
}

func (s *Server) handleWS(w http.ResponseWriter, r *http.Request) {
	sessionID := r.PathValue("id")
	channel := r.PathValue("channel")
	if channel != "fs" && channel != "tests" && channel != "pty" {
		http.Error(w, "unknown channel", http.StatusNotFound)
		return
	}

	token := extractBearerOrQueryToken(r)
	if err := ValidateToken(token, s.secret, sessionID, channel); err != nil {
		http.Error(w, "unauthorized", http.StatusUnauthorized)
		return
	}

	if st := s.mgr.GetStatus(sessionID); !st.Exists {
		http.Error(w, "session not found", http.StatusNotFound)
		return
	}

	conn, err := wsUpgrader.Upgrade(w, r, nil)
	if err != nil {
		return
	}
	defer conn.Close()

	switch channel {
	case "fs":
		s.serveFS(r, conn, sessionID)
	case "tests":
		s.serveTests(r, conn, sessionID)
	case "pty":
		// ponytail: Phase 0 uses line/command execution over WSS; upgrade to full PTY (creack/pty + resize) for Phase 2 Incident ER.
		s.servePTY(r, conn, sessionID)
	}
}

func (s *Server) serveFS(r *http.Request, conn *websocket.Conn, sessionID string) {
	type fsReq struct {
		Action  string `json:"action"`
		Path    string `json:"path"`
		Content string `json:"content"`
	}
	for {
		var req fsReq
		if err := conn.ReadJSON(&req); err != nil {
			return
		}
		switch req.Action {
		case "list":
			files, err := s.mgr.ListFiles(sessionID)
			if err != nil {
				_ = conn.WriteJSON(map[string]any{"ok": false, "error": err.Error()})
				continue
			}
			_ = conn.WriteJSON(map[string]any{"ok": true, "files": files})
		case "read":
			content, err := s.mgr.ReadFile(sessionID, req.Path)
			if err != nil {
				_ = conn.WriteJSON(map[string]any{"ok": false, "error": err.Error()})
				continue
			}
			_ = conn.WriteJSON(map[string]any{"ok": true, "path": req.Path, "content": content})
		case "write":
			if err := s.mgr.WriteFile(r.Context(), sessionID, req.Path, req.Content); err != nil {
				_ = conn.WriteJSON(map[string]any{"ok": false, "error": err.Error()})
				continue
			}
			_ = conn.WriteJSON(map[string]any{"ok": true, "path": req.Path})
		case "snapshot":
			sha, err := s.mgr.CreateSnapshot(r.Context(), sessionID)
			if err != nil {
				_ = conn.WriteJSON(map[string]any{"ok": false, "error": err.Error()})
				continue
			}
			_ = conn.WriteJSON(map[string]any{"ok": true, "sha256": sha})
		default:
			_ = conn.WriteJSON(map[string]any{"ok": false, "error": "unsupported fs action"})
		}
	}
}

func (s *Server) serveTests(r *http.Request, conn *websocket.Conn, sessionID string) {
	for {
		var raw map[string]any
		if err := conn.ReadJSON(&raw); err != nil {
			return
		}
		summary, err := s.mgr.RunPublicTests(r.Context(), sessionID)
		if err != nil {
			_ = conn.WriteJSON(map[string]any{"ok": false, "error": err.Error()})
			continue
		}
		payload, _ := json.Marshal(map[string]any{
			"ok":             true,
			"passed":         summary.Passed,
			"failed":         summary.Failed,
			"exit_code":      summary.ExitCode,
			"duration_ms":    summary.DurationMs,
			"output_excerpt": summary.OutputExcerpt,
		})
		_ = conn.WriteMessage(websocket.TextMessage, payload)
	}
}

func (s *Server) servePTY(r *http.Request, conn *websocket.Conn, sessionID string) {
	type ptyReq struct {
		Cmd string `json:"cmd"`
	}
	for {
		var req ptyReq
		if err := conn.ReadJSON(&req); err != nil {
			return
		}
		if strings.TrimSpace(req.Cmd) == "" {
			_ = conn.WriteJSON(map[string]any{"ok": false, "error": "empty cmd"})
			continue
		}
		res, err := s.mgr.ExecCommand(r.Context(), sessionID, req.Cmd)
		if err != nil {
			_ = conn.WriteJSON(map[string]any{"ok": false, "error": err.Error()})
			continue
		}
		_ = conn.WriteJSON(map[string]any{
			"ok":          true,
			"exit_code":   res.ExitCode,
			"stdout":      res.Stdout,
			"stderr":      res.Stderr,
			"duration_ms": res.DurationMs,
		})
	}
}

func extractBearerOrQueryToken(r *http.Request) string {
	auth := r.Header.Get("Authorization")
	if strings.HasPrefix(auth, "Bearer ") {
		return strings.TrimSpace(strings.TrimPrefix(auth, "Bearer "))
	}
	return r.URL.Query().Get("token")
}
