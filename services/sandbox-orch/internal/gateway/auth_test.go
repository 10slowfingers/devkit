package gateway

import (
	"testing"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

func signTestToken(t *testing.T, secret, sub string, scopes []string, exp time.Time) string {
	t.Helper()
	claims := jwt.MapClaims{
		"sub":   sub,
		"scope": scopes,
		"iat":   time.Now().Unix(),
		"exp":   exp.Unix(),
	}
	tok := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
	s, err := tok.SignedString([]byte(secret))
	if err != nil {
		t.Fatal(err)
	}
	return s
}

func TestValidateGatewayTokenRules(t *testing.T) {
	secret := "test_gateway_secret_at_least_32_chars"
	now := time.Now()

	valid := signTestToken(t, secret, "sess-1", []string{"pty", "fs", "tests"}, now.Add(15*time.Minute))
	if err := ValidateToken(valid, secret, "sess-1", "pty"); err != nil {
		t.Fatalf("expected valid token, got error: %v", err)
	}

	if err := ValidateToken(valid, secret, "sess-other", "pty"); err == nil {
		t.Fatalf("expected rejection for mismatched session_id")
	}

	expired := signTestToken(t, secret, "sess-1", []string{"pty", "fs", "tests"}, now.Add(-1*time.Minute))
	if err := ValidateToken(expired, secret, "sess-1", "pty"); err == nil {
		t.Fatalf("expected rejection for expired token")
	}

	missingScope := signTestToken(t, secret, "sess-1", []string{"fs"}, now.Add(15*time.Minute))
	if err := ValidateToken(missingScope, secret, "sess-1", "pty"); err == nil {
		t.Fatalf("expected rejection when required scope missing")
	}

	wrongSecret := signTestToken(t, "wrong_secret_at_least_32_characters", "sess-1", []string{"pty"}, now.Add(15*time.Minute))
	if err := ValidateToken(wrongSecret, secret, "sess-1", "pty"); err == nil {
		t.Fatalf("expected rejection for invalid signature")
	}
}
