// Copy alongside the API evidence extensions into the pinned sandbox package.
package sandbox

import (
	"bytes"
	"context"
	"crypto/ed25519"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

func apiOperationalFixture(t *testing.T, handler http.HandlerFunc) *APIEvidenceAdapter {
	t.Helper()
	root := t.TempDir()
	stage, receipts := filepath.Join(root, "stage"), filepath.Join(root, "receipts")
	for _, dir := range []string{stage, receipts} {
		if err := os.Mkdir(dir, 0700); err != nil {
			t.Fatal(err)
		}
	}
	server := httptest.NewServer(handler)
	t.Cleanup(server.Close)
	a, err := NewAPIEvidenceAdapter(NewClient(server.URL, ""), stage, receipts,
		map[string]string{"assessment": "alice", "other": "bob"}, bytes.Repeat([]byte{27}, 32))
	if err != nil {
		t.Fatal(err)
	}
	return a
}

func TestAPIEvidenceProducerTrust(t *testing.T) {
	output := `{"schema_version":"api-testing/1.0","assessment_id":"assessment","target":"isolated","redaction":"allowlisted-metadata","skill":"api-coverage-analyzer"}`
	a := apiOperationalFixture(t, func(w http.ResponseWriter, req *http.Request) {
		if req.Method == http.MethodDelete {
			json.NewEncoder(w).Encode(DeleteResponse{Deleted: true})
		} else {
			json.NewEncoder(w).Encode(ExecResponse{Stdout: output})
		}
	})
	private := ed25519.NewKeyFromSeed(bytes.Repeat([]byte{43}, 32))
	key := APIProducerTrust{
		Producer: "fixture", KeyID: "key-one", Version: "v1", Provenance: apiDigest([]byte("fixture-source")),
		PublicKey: private.Public().(ed25519.PublicKey), NotBefore: time.Now().Add(-time.Hour),
		NotAfter: time.Now().Add(time.Hour), Grants: []APIProducerGrant{
			{"assessment", "isolated", "api-coverage-analyzer", "http-observation"},
		},
	}
	raw := []byte(output)
	now := time.Now().UTC()
	stmt := APIProducerStatement{
		Input: APIEvidenceInput{Assessment: "assessment", Owner: "alice", Target: "isolated",
			Skill: "api-coverage-analyzer", ProducerID: key.Producer, ProducerKeyID: key.KeyID,
			ProducerVersion: key.Version, ProducerProvenance: key.Provenance, EvidenceType: "http-observation",
			InputSHA: apiDigest(raw)},
		Nonce: apiDigest([]byte("nonce")), IssuedAt: now.Add(-time.Minute), ExpiresAt: now.Add(time.Minute),
		Redaction: "allowlisted-metadata",
	}
	sig := func(stmt APIProducerStatement, key ed25519.PrivateKey) []byte {
		t.Helper()
		message, err := APIProducerSigningBytes(stmt)
		if err != nil {
			t.Fatal(err)
		}
		return ed25519.Sign(key, message)
	}
	registry, err := NewAPIProducerRegistry(a, []APIProducerTrust{key})
	if err != nil {
		t.Fatal(err)
	}
	deny := func(registry *APIProducerRegistry, owner string, statement APIProducerStatement, signature, data []byte) {
		t.Helper()
		if _, _, err := registry.Execute(context.Background(), owner, statement, signature, data); !errors.Is(err, errAPIRejected) {
			t.Fatalf("invalid evidence accepted: %v", err)
		}
	}
	for _, change := range []func(*APIProducerStatement){
		func(s *APIProducerStatement) { s.Input.ProducerID = "unknown" },
		func(s *APIProducerStatement) { s.Input.EvidenceType = "other" },
		func(s *APIProducerStatement) { s.Input.Target = "foreign" },
		func(s *APIProducerStatement) { s.ExpiresAt = now.Add(-time.Second) },
		func(s *APIProducerStatement) { s.Redaction = "raw" },
	} {
		invalid := stmt
		change(&invalid)
		deny(registry, "alice", invalid, sig(invalid, private), raw)
	}
	good := sig(stmt, private)
	deny(registry, "bob", stmt, good, raw)
	deny(registry, "alice", stmt, bytes.Repeat([]byte{9}, 64), raw)
	deny(registry, "alice", stmt, good, append(bytes.Clone(raw), ' '))
	revoked := key
	revoked.Revoked = true
	revokedRegistry, err := NewAPIProducerRegistry(a, []APIProducerTrust{revoked})
	if err != nil {
		t.Fatal(err)
	}
	deny(revokedRegistry, "alice", stmt, good, raw)

	// A second approval process sharing the same durable journal cannot consume
	// the same statement, even though its in-memory execution slot is separate.
	secondAdapter, err := NewAPIEvidenceAdapter(a.client, a.workspace, a.receipts, a.owners, a.producerKey)
	if err != nil {
		t.Fatal(err)
	}
	second, err := NewAPIProducerRegistry(secondAdapter, []APIProducerTrust{key})
	if err != nil {
		t.Fatal(err)
	}
	var passed atomic.Int32
	var wg sync.WaitGroup
	for _, registry := range []*APIProducerRegistry{registry, second} {
		wg.Go(func() {
			run, _, err := registry.Execute(context.Background(), "alice", stmt, good, raw)
			if err == nil && run.Status == "COMPLETED" && run.ProducerID == key.Producer {
				passed.Add(1)
			}
		})
	}
	wg.Wait()
	if passed.Load() != 1 {
		t.Fatal("nonce was not consumed exactly once")
	}
	deny(second, "alice", stmt, good, raw)
}

func TestAPIEvidenceRecoverOwnedInterruptedRun(t *testing.T) {
	var deleted atomic.Int32
	a := apiOperationalFixture(t, func(w http.ResponseWriter, req *http.Request) {
		if req.Method == http.MethodDelete {
			deleted.Add(1)
			json.NewEncoder(w).Encode(DeleteResponse{Deleted: true})
		}
	})
	run := APIEvidenceRun{APIEvidenceInput: APIEvidenceInput{Assessment: "assessment", Owner: "alice"},
		ID: "api-12345678901234567890123456789012", Started: time.Now().Add(-time.Minute),
		Status: "INTERRUPTED", ExitCode: -1, CleanupPending: true}
	stage := filepath.Join(a.workspace, run.ID)
	if err := os.Mkdir(stage, 0700); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(stage, "input.json"), []byte("fixture"), 0600); err != nil {
		t.Fatal(err)
	}
	if _, err := a.Recover(context.Background(), "alice", "assessment", run.ID); !errors.Is(err, errAPIRejected) {
		t.Fatal("unsealed orphan was removed")
	}
	if err := a.persist(run); err != nil {
		t.Fatal(err)
	}
	if _, err := a.Recover(context.Background(), "bob", "other", run.ID); !errors.Is(err, errAPIRejected) {
		t.Fatal("recovery bypassed ownership")
	}
	for range 2 {
		got, err := a.Recover(context.Background(), "alice", "assessment", run.ID)
		if err != nil || got.RecoveredAt == nil || got.CleanupPending || got.Status != "INTERRUPTED" ||
			got.OutputSHA != "" || len(got.Assertions) != 0 {
			t.Fatalf("incorrect recovery: %+v %v", got, err)
		}
	}
	if _, err := os.Lstat(stage); !errors.Is(err, os.ErrNotExist) || deleted.Load() != 1 {
		t.Fatal("recovery was not idempotent")
	}
}
