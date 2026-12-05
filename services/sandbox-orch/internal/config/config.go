package config

import (
	"os"
	"path/filepath"
	"time"
)

// Config holds runtime and server configuration for services/sandbox-orch.
type Config struct {
	// ponytail: Allows explicit SANDBOX_RUNTIME=runc override for macOS/Docker Desktop local dev;
	// production, CI, and Linux/WSL2-Engine hosts MUST default to "runsc".
	Runtime          string
	GatewayJWTSecret string
	GatewayWSSURL    string
	GRPCAddr         string
	GatewayAddr      string
	RedisURL         string
	ScenariosDir     string
	WorkspaceRoot    string
	SandboxImage     string
	SessionTTL       time.Duration
}

// LoadFromEnv loads Config from environment variables with safe Phase 0 defaults.
func LoadFromEnv() Config {
	return Config{
		Runtime:          envOrDefault("SANDBOX_RUNTIME", "runsc"),
		GatewayJWTSecret: envOrDefault("GATEWAY_JWT_SECRET", "dev_gateway_jwt_secret_at_least_32_chars"),
		GatewayWSSURL:    envOrDefault("GATEWAY_WSS_URL", "ws://localhost:8090"),
		GRPCAddr:         envOrDefault("SANDBOX_GRPC_ADDR", ":50051"),
		GatewayAddr:      envOrDefault("SANDBOX_GATEWAY_ADDR", ":8090"),
		RedisURL:         envOrDefault("REDIS_URL", ""),
		ScenariosDir:     envOrDefault("SCENARIOS_DIR", defaultScenariosDir()),
		WorkspaceRoot:    envOrDefault("SANDBOX_WORKSPACE_ROOT", filepath.Join(os.TempDir(), "devkit-workspaces")),
		SandboxImage:     envOrDefault("SANDBOX_IMAGE_PYTHON", "devkit-sandbox-python:latest"),
		SessionTTL:       50 * time.Minute,
	}
}

func envOrDefault(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

func defaultScenariosDir() string {
	wd, err := os.Getwd()
	if err == nil {
		for dir := wd; dir != filepath.Dir(dir); dir = filepath.Dir(dir) {
			candidate := filepath.Join(dir, "scenarios")
			if info, statErr := os.Stat(candidate); statErr == nil && info.IsDir() {
				return candidate
			}
		}
	}
	return "scenarios"
}
