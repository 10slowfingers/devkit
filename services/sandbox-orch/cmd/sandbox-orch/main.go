package main

import (
	"context"
	"errors"
	"log"
	"net"
	"net/http"
	"os/signal"
	"syscall"
	"time"

	"google.golang.org/grpc"

	sandboxpb "github.com/10slowfingers/devkit/services/sandbox-orch/gen/sandboxpb"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/config"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/events"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/gateway"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/grpcserver"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/manager"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/runtime"
)

func main() {
	cfg := config.LoadFromEnv()

	var pub events.Publisher
	if cfg.RedisURL != "" {
		redisPub, err := events.NewRedisPublisher(cfg.RedisURL)
		if err != nil {
			log.Fatalf("init redis publisher: %v", err)
		}
		pub = redisPub
	} else {
		pub = events.NewInMemoryPublisher()
	}

	runner := &runtime.DockerRunner{Runtime: cfg.Runtime}
	mgr := manager.NewManager(cfg, runner, pub)

	lis, err := net.Listen("tcp", cfg.GRPCAddr)
	if err != nil {
		log.Fatalf("listen grpc %s: %v", cfg.GRPCAddr, err)
	}
	grpcSrv := grpc.NewServer()
	sandboxpb.RegisterSandboxServiceServer(grpcSrv, grpcserver.NewServer(mgr))

	httpSrv := &http.Server{
		Addr:    cfg.GatewayAddr,
		Handler: gateway.NewServer(mgr, cfg.GatewayJWTSecret).Handler(),
	}

	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()

	go func() {
		log.Printf("sandbox-orch gRPC listening on %s (runtime=%s)", cfg.GRPCAddr, cfg.Runtime)
		if err := grpcSrv.Serve(lis); err != nil {
			log.Printf("grpc server stopped: %v", err)
		}
	}()

	go func() {
		log.Printf("sandbox-orch WSS gateway listening on %s", cfg.GatewayAddr)
		if err := httpSrv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Printf("gateway server stopped: %v", err)
		}
	}()

	<-ctx.Done()
	log.Println("shutting down sandbox-orch...")
	grpcSrv.GracefulStop()
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	_ = httpSrv.Shutdown(shutdownCtx)
}
