package grpcserver

import (
	"context"
	"errors"

	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"

	sandboxpb "github.com/10slowfingers/devkit/services/sandbox-orch/gen/sandboxpb"
	"github.com/10slowfingers/devkit/services/sandbox-orch/internal/manager"
)

// Server implements devkit.sandbox.v1.SandboxService over gRPC.
type Server struct {
	sandboxpb.UnimplementedSandboxServiceServer
	mgr *manager.Manager
}

// NewServer constructs a SandboxService gRPC server.
func NewServer(mgr *manager.Manager) *Server {
	return &Server{mgr: mgr}
}

func (s *Server) Provision(ctx context.Context, req *sandboxpb.ProvisionRequest) (*sandboxpb.ProvisionResponse, error) {
	alloc, err := s.mgr.Claim(ctx, req.SessionId, req.Mode, req.Template, req.CodeLanguage)
	if err != nil {
		return nil, status.Errorf(codes.Internal, "provision failed: %v", err)
	}
	return &sandboxpb.ProvisionResponse{
		PodRef:          alloc.PodRef,
		Ready:           alloc.Ready,
		ReadyEtaSeconds: alloc.ReadyETASeconds,
		GatewayWssUrl:   alloc.GatewayWSSURL,
	}, nil
}

func (s *Server) Claim(ctx context.Context, req *sandboxpb.ClaimRequest) (*sandboxpb.ClaimResponse, error) {
	alloc, err := s.mgr.Claim(ctx, req.SessionId, req.Mode, req.Template, req.CodeLanguage)
	if err != nil {
		return nil, status.Errorf(codes.Internal, "claim failed: %v", err)
	}
	return &sandboxpb.ClaimResponse{
		PodRef:          alloc.PodRef,
		Ready:           alloc.Ready,
		ReadyEtaSeconds: alloc.ReadyETASeconds,
		GatewayWssUrl:   alloc.GatewayWSSURL,
	}, nil
}

func (s *Server) Release(ctx context.Context, req *sandboxpb.ReleaseRequest) (*sandboxpb.ReleaseResponse, error) {
	released, err := s.mgr.Release(ctx, req.SessionId)
	if err != nil {
		return nil, status.Errorf(codes.Internal, "release failed: %v", err)
	}
	return &sandboxpb.ReleaseResponse{Released: released}, nil
}

func (s *Server) GetStatus(_ context.Context, req *sandboxpb.GetStatusRequest) (*sandboxpb.GetStatusResponse, error) {
	st := s.mgr.GetStatus(req.SessionId)
	return &sandboxpb.GetStatusResponse{
		Exists:          st.Exists,
		Ready:           st.Ready,
		PodRef:          st.PodRef,
		ReadyEtaSeconds: st.ReadyETASeconds,
	}, nil
}

func (s *Server) RunHiddenTests(ctx context.Context, req *sandboxpb.HiddenTestsRequest) (*sandboxpb.HiddenTestsResponse, error) {
	res, err := s.mgr.RunHiddenTests(ctx, req.SessionId, req.Template, req.CodeLanguage)
	if err != nil {
		if errors.Is(err, manager.ErrSessionNotFound) {
			return nil, status.Error(codes.NotFound, "session not found")
		}
		return nil, status.Errorf(codes.Internal, "hidden tests failed: %v", err)
	}
	return &sandboxpb.HiddenTestsResponse{
		Passed:        res.Passed,
		Failed:        res.Failed,
		ExitCode:      res.ExitCode,
		DurationMs:    res.DurationMs,
		OutputExcerpt: res.OutputExcerpt,
	}, nil
}
