package gateway

import (
	"errors"
	"fmt"
	"slices"

	"github.com/golang-jwt/jwt/v5"
)

var (
	ErrUnauthorized   = errors.New("unauthorized")
	ErrMissingScope   = errors.New("missing required scope")
	ErrInvalidSubject = errors.New("token subject mismatch")
)

type gatewayClaims struct {
	Scope []string `json:"scope"`
	jwt.RegisteredClaims
}

// ValidateToken verifies an HS256 gateway token for a given session and scope.
func ValidateToken(tokenStr, secret, expectedSessionID, requiredScope string) error {
	if tokenStr == "" {
		return ErrUnauthorized
	}
	var claims gatewayClaims
	token, err := jwt.ParseWithClaims(
		tokenStr,
		&claims,
		func(_ *jwt.Token) (any, error) {
			return []byte(secret), nil
		},
		jwt.WithValidMethods([]string{jwt.SigningMethodHS256.Alg()}),
		jwt.WithExpirationRequired(),
	)
	if err != nil || !token.Valid {
		return fmt.Errorf("%w: %v", ErrUnauthorized, err)
	}
	if claims.Subject != expectedSessionID {
		return ErrInvalidSubject
	}
	if requiredScope != "" && !slices.Contains(claims.Scope, requiredScope) {
		return ErrMissingScope
	}
	return nil
}
