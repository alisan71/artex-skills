// Package sandbox extension for the pinned ARTEX runner.
package sandbox

import (
	"bytes"
	"context"
	"crypto/ed25519"
	"encoding/json"
	"os"
	"path/filepath"
	"time"
)

type APIProducerTrust struct {
	Producer, KeyID, Version, Provenance string
	PublicKey                            ed25519.PublicKey
	NotBefore, NotAfter                  time.Time
	Revoked                              bool
	Grants                               []APIProducerGrant
}

type APIProducerGrant struct {
	Assessment, Target, Skill, EvidenceType string
}

type APIProducerStatement struct {
	Input     APIEvidenceInput `json:"input"`
	Nonce     string           `json:"nonce"`
	IssuedAt  time.Time        `json:"issued_at"`
	ExpiresAt time.Time        `json:"expires_at"`
	Redaction string           `json:"redaction"`
}

// APIProducerRegistry is configured from the trusted service's approved key
// inventory. Reconstruct it from current grants when inventory changes.
type APIProducerRegistry struct {
	adapter *APIEvidenceAdapter
	keys    map[[2]string]APIProducerTrust
}

func NewAPIProducerRegistry(adapter *APIEvidenceAdapter, trust []APIProducerTrust) (*APIProducerRegistry, error) {
	if adapter == nil {
		return nil, errAPIRejected
	}
	registry := &APIProducerRegistry{adapter: adapter, keys: make(map[[2]string]APIProducerTrust)}
	publicKeys := make(map[string]string)
	for _, key := range trust {
		id := [2]string{key.Producer, key.KeyID}
		if _, exists := registry.keys[id]; exists || !apiAlias.MatchString(key.Producer) ||
			!apiAlias.MatchString(key.KeyID) || !apiAlias.MatchString(key.Version) ||
			!apiSHA.MatchString(key.Provenance) || !key.NotBefore.Before(key.NotAfter) ||
			len(key.PublicKey) != ed25519.PublicKeySize || len(key.Grants) == 0 {
			return nil, errAPIRejected
		}
		for _, grant := range key.Grants {
			if adapter.owners[grant.Assessment] == "" || !apiAlias.MatchString(grant.Target) ||
				!apiModes[grant.Skill] || !apiAlias.MatchString(grant.EvidenceType) {
				return nil, errAPIRejected
			}
		}
		fingerprint := apiDigest(key.PublicKey)
		if previous, exists := publicKeys[fingerprint]; exists && previous != key.Producer {
			return nil, errAPIRejected
		}
		publicKeys[fingerprint] = key.Producer
		key.PublicKey = bytes.Clone(key.PublicKey)
		key.Grants = append([]APIProducerGrant(nil), key.Grants...)
		registry.keys[id] = key
	}
	return registry, nil
}

func APIProducerSigningBytes(statement APIProducerStatement) ([]byte, error) {
	payload, err := json.Marshal(statement)
	if err != nil {
		return nil, err
	}
	return append([]byte("artex-api-evidence-producer/v2\x00"), payload...), nil
}

func (r *APIProducerRegistry) verify(statement APIProducerStatement, signature []byte, now time.Time) error {
	in := statement.Input
	key, ok := r.keys[[2]string{in.ProducerID, in.ProducerKeyID}]
	if !ok || key.Revoked || key.Version != in.ProducerVersion || key.Provenance != in.ProducerProvenance ||
		!apiSHA.MatchString(statement.Nonce) || statement.Redaction != "allowlisted-metadata" ||
		statement.IssuedAt.Before(key.NotBefore) || statement.IssuedAt.After(now) ||
		!statement.ExpiresAt.After(now) || statement.ExpiresAt.After(key.NotAfter) ||
		statement.ExpiresAt.Sub(statement.IssuedAt) > 5*time.Minute {
		return errAPIRejected
	}
	grant := APIProducerGrant{in.Assessment, in.Target, in.Skill, in.EvidenceType}
	for _, allowed := range key.Grants {
		if grant == allowed {
			body, err := APIProducerSigningBytes(statement)
			if err == nil && ed25519.Verify(key.PublicKey, body, signature) {
				return nil
			}
			break
		}
	}
	return errAPIRejected
}

func (r *APIProducerRegistry) Execute(ctx context.Context, principal string, statement APIProducerStatement,
	signature, artifact []byte) (APIEvidenceRun, []byte, error) {
	if len(statement.Input.Evidence) > 64 || len(artifact) > apiEvidenceLimit ||
		!r.adapter.owned(principal, statement.Input.Assessment) ||
		r.verify(statement, signature, time.Now()) != nil {
		return APIEvidenceRun{}, nil, errAPIRejected
	}
	return r.adapter.execute(ctx, principal, statement.Input, artifact, func() error {
		if err := r.verify(statement, signature, time.Now()); err != nil {
			return err
		}
		// Exclusive creation and directory sync make consumption durable even
		// if the service dies before the runner starts. Retry with a new nonce.
		name := ".nonce-" + apiDigest([]byte(statement.Input.ProducerID+":"+statement.Nonce))
		file, err := os.OpenFile(filepath.Join(r.adapter.receipts, name), os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if err != nil {
			return errAPIRejected
		}
		syncErr, closeErr := file.Sync(), file.Close()
		dir, err := os.Open(r.adapter.receipts)
		if err != nil || syncErr != nil || closeErr != nil {
			if dir != nil {
				dir.Close()
			}
			return errAPIRejected
		}
		defer dir.Close()
		return dir.Sync()
	})
}
