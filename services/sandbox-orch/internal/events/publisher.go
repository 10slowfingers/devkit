package events

import (
	"context"
	"encoding/json"
	"fmt"
	"sync"
	"time"

	"github.com/redis/go-redis/v9"
)

// Envelope matches packages/event-schema/schemas/event-envelope.schema.json.
type Envelope struct {
	SessionID  string         `json:"session_id"`
	Seq        int64          `json:"seq"`
	ServerTSMs int64          `json:"server_ts_ms"`
	ClientTSMs *int64         `json:"client_ts_ms,omitempty"`
	Source     string         `json:"source"`
	Type       string         `json:"type"`
	Payload    map[string]any `json:"payload"`
}

// Publisher appends server-authoritative sandbox events to a session event stream.
type Publisher interface {
	Publish(ctx context.Context, sessionID, eventType string, payload map[string]any) (Envelope, error)
	ReadAll(ctx context.Context, sessionID string) ([]Envelope, error)
}

// InMemoryPublisher stores session events in memory for tests and local runs without Redis.
type InMemoryPublisher struct {
	mu      sync.Mutex
	seqs    map[string]int64
	streams map[string][]Envelope
}

// NewInMemoryPublisher initializes an InMemoryPublisher.
func NewInMemoryPublisher() *InMemoryPublisher {
	return &InMemoryPublisher{
		seqs:    make(map[string]int64),
		streams: make(map[string][]Envelope),
	}
}

func (p *InMemoryPublisher) Publish(_ context.Context, sessionID, eventType string, payload map[string]any) (Envelope, error) {
	p.mu.Lock()
	defer p.mu.Unlock()

	p.seqs[sessionID]++
	env := Envelope{
		SessionID:  sessionID,
		Seq:        p.seqs[sessionID],
		ServerTSMs: time.Now().UnixMilli(),
		Source:     "sandbox",
		Type:       eventType,
		Payload:    payload,
	}
	p.streams[sessionID] = append(p.streams[sessionID], env)
	return env, nil
}

func (p *InMemoryPublisher) ReadAll(_ context.Context, sessionID string) ([]Envelope, error) {
	p.mu.Lock()
	defer p.mu.Unlock()

	src := p.streams[sessionID]
	out := make([]Envelope, len(src))
	copy(out, src)
	return out, nil
}

// RedisPublisher appends sandbox events to Redis Streams (session:{id}:events).
type RedisPublisher struct {
	client *redis.Client
}

// NewRedisPublisher connects to Redis using a redis:// URL.
func NewRedisPublisher(redisURL string) (*RedisPublisher, error) {
	opts, err := redis.ParseURL(redisURL)
	if err != nil {
		return nil, fmt.Errorf("parse redis url: %w", err)
	}
	return &RedisPublisher{client: redis.NewClient(opts)}, nil
}

func (p *RedisPublisher) Publish(ctx context.Context, sessionID, eventType string, payload map[string]any) (Envelope, error) {
	seq, err := p.client.Incr(ctx, fmt.Sprintf("session:%s:seq", sessionID)).Result()
	if err != nil {
		return Envelope{}, fmt.Errorf("incr seq: %w", err)
	}
	env := Envelope{
		SessionID:  sessionID,
		Seq:        seq,
		ServerTSMs: time.Now().UnixMilli(),
		Source:     "sandbox",
		Type:       eventType,
		Payload:    payload,
	}
	raw, err := json.Marshal(env)
	if err != nil {
		return Envelope{}, fmt.Errorf("marshal envelope: %w", err)
	}
	err = p.client.XAdd(ctx, &redis.XAddArgs{
		Stream: fmt.Sprintf("session:%s:events", sessionID),
		Values: map[string]any{"envelope": string(raw)},
	}).Err()
	if err != nil {
		return Envelope{}, fmt.Errorf("xadd event: %w", err)
	}
	return env, nil
}

func (p *RedisPublisher) ReadAll(ctx context.Context, sessionID string) ([]Envelope, error) {
	msgs, err := p.client.XRange(ctx, fmt.Sprintf("session:%s:events", sessionID), "-", "+").Result()
	if err != nil {
		return nil, fmt.Errorf("xrange events: %w", err)
	}
	out := make([]Envelope, 0, len(msgs))
	for _, msg := range msgs {
		raw, ok := msg.Values["envelope"].(string)
		if !ok {
			continue
		}
		var env Envelope
		if err := json.Unmarshal([]byte(raw), &env); err == nil {
			out = append(out, env)
		}
	}
	return out, nil
}
