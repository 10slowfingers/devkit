package events

import (
	"context"
	"testing"
)

func TestInMemoryPublisherAssignsMonotonicSeqAndSandboxSource(t *testing.T) {
	pub := NewInMemoryPublisher()
	ctx := context.Background()

	e1, err := pub.Publish(ctx, "sess-1", "code_diff", map[string]any{"file": "solution.py"})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	e2, err := pub.Publish(ctx, "sess-1", "test_run", map[string]any{"passed": 2, "failed": 0})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	if e1.Seq != 1 || e2.Seq != 2 {
		t.Fatalf("expected seq 1 and 2, got %d and %d", e1.Seq, e2.Seq)
	}
	if e1.Source != "sandbox" || e2.Source != "sandbox" {
		t.Fatalf("expected source=sandbox, got %s and %s", e1.Source, e2.Source)
	}
	if e1.ServerTSMs <= 0 || e2.ServerTSMs < e1.ServerTSMs {
		t.Fatalf("expected valid server_ts_ms, got %d and %d", e1.ServerTSMs, e2.ServerTSMs)
	}

	all, err := pub.ReadAll(ctx, "sess-1")
	if err != nil {
		t.Fatalf("unexpected read error: %v", err)
	}
	if len(all) != 2 {
		t.Fatalf("expected 2 events, got %d", len(all))
	}
}
