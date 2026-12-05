// Copy alongside integrations/artex/api_evidence.go into the pinned sandbox package.
package sandbox

import (
	"bytes"
	"context"
	"crypto/ed25519"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
	"time"
)

type apiFixture = map[string]any

func fixtureJSON(t *testing.T, value any) []byte {
	t.Helper()
	raw, err := json.Marshal(value)
	if err != nil {
		t.Fatal(err)
	}
	return raw
}

// This fixture exposes only synthetic resources on an ephemeral loopback port.
func apiApplication() http.Handler {
	var mu sync.Mutex
	state := "new"
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		defer mu.Unlock()
		reply := func(code int, body string) {
			w.Header().Set("Content-Type", "application/json")
			w.WriteHeader(code)
			io.WriteString(w, body)
		}
		if r.URL.Path == "/health" && r.Method == "GET" {
			reply(200, `{"ok":true}`)
			return
		}
		switch {
		case r.URL.Path != "/widgets/fixture":
			reply(404, `{"error":"missing"}`)
		case r.Header.Get("X-Fixture-Tenant") != "one":
			reply(403, `{"error":"denied"}`)
		case r.Method == "GET":
			reply(200, `{"id":"fixture","state":"`+state+`"}`)
		case r.Method != "PATCH":
			reply(405, `{"error":"method"}`)
		case r.Header.Get("X-Fixture-Role") != "editor" || r.Header.Get("X-Fixture-Principal") != "alice":
			reply(403, `{"error":"denied"}`)
		case r.URL.Query().Get("state") == "":
			reply(400, `{"error":"required"}`)
		case !((state == "new" && r.URL.Query().Get("state") == "ready") ||
			(state == "ready" && r.URL.Query().Get("state") == "new")):
			reply(409, `{"error":"transition"}`)
		default:
			state = r.URL.Query().Get("state")
			reply(200, `{"id":"fixture","state":"`+state+`"}`)
		}
	})
}

func TestNativeAPIEvidenceAcceptance(t *testing.T) {
	image := os.Getenv("ARTEX_API_FIXTURE_IMAGE")
	if image == "" {
		t.Skip("requires disposable API evidence fixture image")
	}
	root, err := os.MkdirTemp("/tmp", "artex-api-phase2-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(root) })
	workspace, receipts, audit := filepath.Join(root, "tasks"), filepath.Join(root, "receipts"), filepath.Join(root, "audit")
	for _, dir := range []string{workspace, receipts} {
		if err := os.Mkdir(dir, 0700); err != nil {
			t.Fatal(err)
		}
	}
	prefix := filepath.Base(root)
	cfg := DockerConfig{SocketPath: "/var/run/docker.sock", WorkerImage: image, ProxyImage: image,
		WorkspaceRoot: workspace, HostWorkspaceRoot: workspace, AuditRoot: audit, HostAuditRoot: audit,
		TaskNetPrefix: prefix + "-", EgressNet: prefix + "-egress"}
	backend := NewDockerBackend(cfg)
	t.Cleanup(func() {
		ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
		defer cancel()
		backend.removeNetwork(ctx, cfg.EgressNet)
	})
	runner, err := NewRunnerServer("disposable-fixture-key", "api-testing-fixture", backend)
	if err != nil {
		t.Fatal(err)
	}
	server := httptest.NewServer(runner.Handler())
	defer server.Close()
	client := NewClient(server.URL, "disposable-fixture-key")
	key := bytes.Repeat([]byte{27}, 32)
	owners := map[string]string{"assessment-one": "alice", "assessment-two": "bob"}
	adapter, err := NewAPIEvidenceAdapter(client, workspace, receipts, owners, key)
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 180*time.Second)
	defer cancel()
	app := httptest.NewServer(apiApplication())
	defer app.Close()
	fetch := func(method, path, tenant, role string) apiFixture {
		t.Helper()
		req, err := http.NewRequestWithContext(ctx, method, app.URL+path, nil)
		if err != nil {
			t.Fatal(err)
		}
		req.Header.Set("X-Fixture-Tenant", tenant)
		req.Header.Set("X-Fixture-Role", role)
		req.Header.Set("X-Fixture-Principal", "alice")
		res, err := app.Client().Do(req)
		if err != nil {
			t.Fatal(err)
		}
		defer res.Body.Close()
		var value apiFixture
		if err := json.NewDecoder(res.Body).Decode(&value); err != nil {
			t.Fatal(err)
		}
		return apiFixture{"status": res.StatusCode, "body": value}
	}
	read := fetch("GET", "/widgets/fixture", "one", "reader")
	denied := fetch("GET", "/widgets/fixture", "two", "reader")
	invalid := fetch("PATCH", "/widgets/fixture?state=archived", "one", "editor")
	unchanged := fetch("GET", "/widgets/fixture", "one", "reader")
	updated := fetch("PATCH", "/widgets/fixture?state=ready", "one", "editor")
	ready := fetch("GET", "/widgets/fixture", "one", "reader")
	rollback := fetch("PATCH", "/widgets/fixture?state=new", "one", "editor")
	reread := fetch("GET", "/widgets/fixture", "one", "reader")
	passed := read["status"] == 200 && read["body"].(apiFixture)["state"] == "new" &&
		updated["status"] == 200 && updated["body"].(apiFixture)["state"] == "ready" &&
		invalid["status"] == 409 && denied["status"] == 403 &&
		denied["body"].(apiFixture)["id"] == nil && unchanged["body"].(apiFixture)["state"] == "new" &&
		ready["body"].(apiFixture)["state"] == "ready" && rollback["body"].(apiFixture)["state"] == "new" &&
		reread["body"].(apiFixture)["state"] == "new"
	if !passed {
		t.Fatal("synthetic API contract failed")
	}
	ref := func(index int) APIEvidenceRef { return APIEvidenceRef{"fixture", "observations", index} }
	observations := []apiFixture{read, denied, invalid, updated, unchanged, ready, rollback, reread}
	digest := apiDigest(fixtureJSON(t, observations))
	artifact := apiFixture{"producer": "fixture", "source": "observations", "sha256": digest,
		"record_count": len(observations), "kind": "execution"}
	path := "/widgets/{_}"
	endpoint := apiDigest([]byte(`["isolated","GET","/widgets/{_}"]`))
	auth := apiFixture{"principal": "alice", "tenant": "one", "role": "reader", "session": "synthetic"}
	param := apiFixture{"location": "path", "name": "id"}
	op := apiFixture{"method": "GET", "path": path, "parameters": []apiFixture{param, {"location": "query", "name": "view"}}}
	patch := apiFixture{"method": "PATCH", "path": path, "parameters": []apiFixture{{"location": "query", "name": "state", "required": true}}}
	omitted := apiFixture{"method": "GET", "path": "/health"}
	scenario := apiFixture{"endpoint_id": endpoint, "category": "valid", "authentication": auth, "parameters": []apiFixture{param}}
	execution := apiFixture{"timestamp": "2026-01-01T00:00:00Z", "expected_result": "PASS", "actual_result": "PASS",
		"assertions": []string{"PASS"}, "execution_status": "COMPLETED", "evidence": []APIEvidenceRef{ref(0)}}
	for name, value := range scenario {
		execution[name] = value
	}
	patchEndpoint := apiDigest([]byte(`["isolated","PATCH","/widgets/{_}"]`))
	healthEndpoint := apiDigest([]byte(`["isolated","GET","/health"]`))
	patchAuth := apiFixture{"principal": "alice", "tenant": "one", "role": "editor", "session": "synthetic"}
	patchScenario := apiFixture{"endpoint_id": patchEndpoint, "category": "error-handling",
		"authentication": patchAuth, "parameters": []apiFixture{{"location": "query", "name": "state"}}}
	omittedScenario := apiFixture{"endpoint_id": healthEndpoint, "category": "valid", "authentication": auth}
	record := func(fields apiFixture, when string, index int) apiFixture {
		row := apiFixture{"timestamp": when, "expected_result": "PASS", "actual_result": "PASS",
			"assertions": []string{"PASS"}, "execution_status": "COMPLETED", "evidence": []APIEvidenceRef{ref(index)}}
		for name, value := range fields {
			row[name] = value
		}
		return row
	}
	recs := []apiFixture{record(scenario, "2026-01-02T00:00:00Z", 7),
		record(patchScenario, "2026-01-02T00:00:01Z", 2)}
	required := []apiFixture{scenario, patchScenario, omittedScenario}
	operations := []apiFixture{op, patch, omitted}
	docs := map[string]apiFixture{
		"api-coverage-analyzer":   {"executions": recs, "requirements": required},
		"api-test-case-generator": {"authentication": auth},
		"api-authorization-auditor": {"checks": []apiFixture{{"endpoint_id": endpoint,
			"authentication": apiFixture{"principal": "alice", "tenant": "two", "role": "reader", "session": "synthetic"},
			"resource":       "fixture", "resource_owner": "alice", "resource_tenant": "one", "http_status": denied["status"],
			"expected_access": "DENY", "observed_access": "DENY", "data_check": "PASS",
			"side_effect_check": "PASS", "evidence": []APIEvidenceRef{ref(1), ref(4)}}}},
		"stateful-api-workflow-tester": {"initial_state": "new",
			"steps": []apiFixture{
				{"endpoint_id": patchEndpoint, "authentication": patchAuth, "step": "update", "from": "new", "to": "ready"},
				{"endpoint_id": patchEndpoint, "authentication": patchAuth, "step": "cleanup", "from": "ready", "to": "new",
					"purpose": "cleanup", "depends_on": []string{"update"}}},
			"observations": []apiFixture{
				{"step": "update", "before": "new", "after": "ready", "evidence": []APIEvidenceRef{ref(3), ref(5)}},
				{"step": "cleanup", "before": "ready", "after": "new", "evidence": []APIEvidenceRef{ref(6), ref(7)}}}},
		"api-regression-completion-auditor": {"executions": recs, "requirements": required,
			"previous": apiFixture{"operations": operations, "artifacts": []apiFixture{artifact},
				"executions": []apiFixture{execution}, "requirements": []apiFixture{scenario}}},
	}

	for _, skill := range []string{"api-test-case-generator", "api-coverage-analyzer",
		"api-authorization-auditor", "stateful-api-workflow-tester", "api-regression-completion-auditor"} {
		doc := docs[skill]
		t.Run(skill, func(t *testing.T) {
			doc["schema_version"], doc["assessment_id"] = "api-testing/1.0", "assessment-one"
			doc["target"], doc["redaction"] = "isolated", "allowlisted-metadata"
			doc["operations"], doc["artifacts"] = operations, []apiFixture{artifact}
			raw := fixtureJSON(t, doc)
			scope := APIEvidenceInput{Assessment: "assessment-one", Owner: "alice", Target: "isolated",
				Skill: skill, Operation: endpoint, Evidence: []APIEvidenceRef{ref(0)}, InputSHA: apiDigest(raw)}
			if skill == "api-coverage-analyzer" {
				scope.Scenario = "febcb59aaf05db37515b0a7517c3c52e8f1e0eef44bb8c9745ea911b3bfb1e8e"
				scope.Evidence = []APIEvidenceRef{ref(7)}
			}
			signed := apiAttestation(key, scope)
			run := func(principal string, in APIEvidenceInput, sig, data []byte) (APIEvidenceRun, []byte, error) {
				t.Helper()
				return adapter.Execute(ctx, principal, in, sig, data)
			}
			first, output, err := run("alice", scope, signed, raw)
			if err != nil || first.Status != "COMPLETED" || first.ExitCode != 0 ||
				first.OutputSHA != apiDigest(output) || len(first.Assertions) != 1 {
				t.Fatalf("native mode failed: %s %d %v", first.Status, first.ExitCode, err)
			}
			second, repeated, err := run("alice", scope, signed, raw)
			if err != nil || second.ID == first.ID || second.Status != "COMPLETED" || !bytes.Equal(output, repeated) {
				t.Fatal("native invocation was not deterministic")
			}
			if skill == "api-coverage-analyzer" {
				producer := ed25519.NewKeyFromSeed(bytes.Repeat([]byte{74}, 32))
				now := time.Now().UTC()
				scopeV2 := scope
				scopeV2.ProducerID, scopeV2.ProducerKeyID, scopeV2.ProducerVersion = "native-fixture", "key-one", "v1"
				scopeV2.ProducerProvenance, scopeV2.EvidenceType = apiDigest([]byte("native fixture source")), "http-observation"
				registry, err := NewAPIProducerRegistry(adapter, []APIProducerTrust{{
					Producer: scopeV2.ProducerID, KeyID: scopeV2.ProducerKeyID, Version: scopeV2.ProducerVersion,
					Provenance: scopeV2.ProducerProvenance, PublicKey: producer.Public().(ed25519.PublicKey),
					NotBefore: now.Add(-time.Hour), NotAfter: now.Add(time.Hour),
					Grants: []APIProducerGrant{{scopeV2.Assessment, scopeV2.Target, scopeV2.Skill, scopeV2.EvidenceType}},
				}})
				if err != nil {
					t.Fatal(err)
				}
				assertion := APIProducerStatement{Input: scopeV2, Nonce: apiDigest([]byte(t.Name())),
					IssuedAt: now, ExpiresAt: now.Add(time.Minute), Redaction: "allowlisted-metadata"}
				message, err := APIProducerSigningBytes(assertion)
				if err != nil {
					t.Fatal(err)
				}
				signedRun, signedOutput, err := registry.Execute(ctx, "alice", assertion, ed25519.Sign(producer, message), raw)
				if err != nil || signedRun.ScenarioStatus != "VERIFIED" || signedRun.ProducerID != scopeV2.ProducerID ||
					!bytes.Equal(output, signedOutput) {
					t.Fatal("native signed producer execution failed")
				}
			}
			reopened, err := NewAPIEvidenceAdapter(client, workspace, receipts, owners, key)
			if err != nil {
				t.Fatal(err)
			}
			stored, err := reopened.Receipt("alice", "assessment-one", first.ID)
			if err != nil || stored.InputSHA != apiDigest(raw) || stored.OutputSHA != apiDigest(output) ||
				stored.Skill != skill || stored.Operation != endpoint || stored.Scenario != scope.Scenario ||
				!stored.Started.Before(stored.Finished) {
				t.Fatal("durable binding mismatch")
			}
			if scope.Scenario != "" && (stored.ScenarioStatus != "VERIFIED" ||
				len(stored.ScenarioAssertions) != 1 || stored.ScenarioAssertions[0] != "PASS") {
				t.Fatal("scenario assertions were not bound to the receipt")
			}
			forged := filepath.Join(receipts, "forged-"+first.ID+".json")
			if err := os.WriteFile(forged, fixtureJSON(t, stored), 0600); err != nil {
				t.Fatal(err)
			}
			if _, err := reopened.Receipt("alice", "assessment-one", "forged-"+first.ID); !errors.Is(err, errAPIRejected) {
				t.Fatal("forged receipt accepted")
			}
			if _, err := reopened.Receipt("bob", "assessment-two", first.ID); !errors.Is(err, errAPIRejected) {
				t.Fatal("cross-assessment retrieval accepted")
			}
			if _, err := reopened.Receipt("alice", "assessment-one", "../"+first.ID); !errors.Is(err, errAPIRejected) {
				t.Fatal("receipt path traversal accepted")
			}
			swap := scope
			swap.Assessment, swap.Owner = "assessment-two", "bob"
			for _, attempt := range []struct {
				principal string
				in        APIEvidenceInput
				sig, data []byte
			}{{"bob", scope, signed, raw}, {"bob", swap, signed, raw},
				{"alice", scope, nil, raw}, {"alice", scope, signed, append(bytes.Clone(raw), ' ')}} {
				if _, _, err := run(attempt.principal, attempt.in, attempt.sig, attempt.data); !errors.Is(err, errAPIRejected) {
					t.Fatal("substituted artifact accepted")
				}
			}
			for _, invalid := range [][]byte{[]byte("{"), []byte(strings.Repeat("x", apiEvidenceLimit+1))} {
				badScope := scope
				badScope.InputSHA = apiDigest(invalid)
				if _, _, err := run("alice", badScope, apiAttestation(key, badScope), invalid); !errors.Is(err, errAPIRejected) {
					t.Fatal("invalid artifact staged")
				}
			}
			badDoc := apiFixture{}
			for name, value := range doc {
				badDoc[name] = value
			}
			badDoc["operations"] = true
			bad := fixtureJSON(t, badDoc)
			badScope := scope
			badScope.InputSHA = apiDigest(bad)
			failed, failedOutput, err := run("alice", badScope, apiAttestation(key, badScope), bad)
			if err != nil || failed.Status != "FAILED" || failed.ExitCode != 2 || len(failedOutput) != 0 ||
				failed.OutputSHA != "" || len(failed.Assertions) != 0 {
				t.Fatalf("invalid run produced passing evidence: %+v %v", failed, err)
			}
			result := apiFixture{}
			if err := json.Unmarshal(output, &result); err != nil {
				t.Fatal(err)
			}
			switch skill {
			case "api-coverage-analyzer":
				if len(result["coverage"].([]any)) != 3 || len(result["executions"].([]any)) != 2 {
					t.Fatal("incorrect coverage denominators")
				}
				verified := 0
				untested := 0
				for _, item := range result["coverage"].([]any) {
					switch item.(map[string]any)["execution_status"] {
					case "VERIFIED":
						verified++
					case "NOT_TESTED":
						untested++
					}
				}
				exercised := 0
				for _, item := range result["coverage"].([]any) {
					coverage := item.(map[string]any)
					switch coverage["endpoint_id"] {
					case endpoint:
						exercised += 2 - len(coverage["untested_parameters"].([]any))
					case patchEndpoint:
						exercised += 1 - len(coverage["untested_parameters"].([]any))
					}
				}
				passing := 0
				for _, item := range result["requirements"].([]any) {
					if item.(map[string]any)["status"] == "VERIFIED" {
						passing++
					}
				}
				if verified != 2 || untested != 1 || exercised != 2 || passing != 2 {
					t.Fatal("incorrect discovery, execution, assertion or parameter coverage")
				}
				t.Log("discovered operations 3/3, executed operations 2/3, passing required scenarios 2/3, exercised parameters 2/3")
			case "api-test-case-generator":
				plans := result["scenarios"].([]any)
				if len(plans) == 0 {
					t.Fatal("missing plans")
				}
				docs["api-coverage-analyzer"]["scenarios"] = plans
			case "api-authorization-auditor":
				rows := result["results"].([]any)
				if len(rows) != 1 || rows[0].(map[string]any)["verdict"] != "PASS" {
					t.Fatal("cross-tenant assertion missing")
				}
				t.Log("authorization contexts observed 1/1, authorization verified 1/1")
			case "stateful-api-workflow-tester":
				rows := result["results"].([]any)
				if len(rows) != 2 || rows[0].(map[string]any)["status"] != "VERIFIED" || result["cleanup"] != "VERIFIED" {
					t.Fatal("incorrect workflow verification")
				}
				t.Log("stateful transitions verified 2/2, cleanup verified 1/1")
			case "api-regression-completion-auditor":
				if result["complete"] != false || len(result["missing_historical_tests"].([]any)) != 0 ||
					len(result["stale_historical_tests"].([]any)) != 0 ||
					len(result["pending_requirements"].([]any)) != 1 {
					t.Fatal("omitted requirement did not block completion")
				}
				t.Log("historical tests rerun 1/1, omitted requirements 1/3")
			}
		})
	}
	t.Run("native-recovery", func(t *testing.T) {
		id := "api-" + apiDigest([]byte(prefix))[:32]
		pending := APIEvidenceRun{APIEvidenceInput: APIEvidenceInput{Assessment: "assessment-one", Owner: "alice"},
			ID: id, Started: time.Now().UTC(), Status: "INTERRUPTED", ExitCode: -1, CleanupPending: true}
		if err := adapter.persist(pending); err != nil {
			t.Fatal(err)
		}
		t.Cleanup(func() {
			cleanup, cancel := context.WithTimeout(context.Background(), 15*time.Second)
			defer cancel()
			if _, err := client.Delete(cleanup, id); err != nil && !errors.Is(err, ErrNotFound) {
				t.Error("runner cleanup failed:", err)
			}
		})
		stopped, err := client.Exec(ctx, id, ExecRequest{Workdir: "/workspace", TimeoutMS: 200,
			Argv: []string{"/usr/local/bin/python", "-IBS", "-c", "import time; time.sleep(20)"}})
		if err != nil || !stopped.TimedOut {
			t.Fatal("controlled container timeout was not observed:", err)
		}
		recovered, err := adapter.Recover(ctx, "alice", "assessment-one", id)
		if err != nil || recovered.Status != "INTERRUPTED" || recovered.RecoveredAt == nil ||
			recovered.OutputSHA != "" || len(recovered.Assertions) != 0 {
			t.Fatal("native interrupted run was not safely reconciled:", err)
		}
	})
	entries, err := os.ReadDir(workspace)
	if err != nil || len(entries) != 0 {
		t.Fatal("staged artifacts remain")
	}
}

// Deliberately synthesized runner control responses exercise conditions that
// the offline worker cannot reliably induce on a loaded Docker host.
func TestAPIEvidenceReceiptInterruption(t *testing.T) {
	root := t.TempDir()
	stage, receipts := filepath.Join(root, "stage"), filepath.Join(root, "receipts")
	for _, path := range []string{stage, receipts} {
		if err := os.Mkdir(path, 0700); err != nil {
			t.Fatal(err)
		}
	}
	key := bytes.Repeat([]byte{27}, 32)
	input := APIEvidenceInput{Assessment: "assessment", Owner: "alice", Target: "isolated",
		Skill: "api-coverage-analyzer"}
	raw := []byte(`{"schema_version":"api-testing/1.0","assessment_id":"assessment","target":"isolated","redaction":"allowlisted-metadata"}`)
	input.InputSHA = apiDigest(raw)
	for _, test := range []struct {
		name, status string
		result       ExecResponse
	}{
		{"timed-out", "INTERRUPTED", ExecResponse{TimedOut: true, Stdout: string(raw)}},
		{"truncated", "FAILED", ExecResponse{Truncated: true, Stdout: string(raw)}},
		{"foreign-output", "FAILED", ExecResponse{Stdout: strings.ReplaceAll(string(raw), "assessment\"", "foreign\"")}},
	} {
		t.Run(test.name, func(t *testing.T) {
			server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				if r.Method == http.MethodDelete {
					json.NewEncoder(w).Encode(DeleteResponse{Deleted: true})
					return
				}
				json.NewEncoder(w).Encode(test.result)
			}))
			defer server.Close()
			adapter, err := NewAPIEvidenceAdapter(NewClient(server.URL, ""), stage, receipts,
				map[string]string{"assessment": "alice"}, key)
			if err != nil {
				t.Fatal(err)
			}
			run, output, err := adapter.Execute(context.Background(), "alice", input, apiAttestation(key, input), raw)
			if err != nil || len(output) != 0 || run.Status != test.status ||
				run.OutputSHA != "" || len(run.Assertions) != 0 || len(run.ScenarioAssertions) != 0 {
				t.Fatal("runner error yielded passing evidence")
			}
			saved := filepath.Join(receipts, run.ID+".json")
			backing := filepath.Join(receipts, "backing-"+run.ID)
			if err := os.Rename(saved, backing); err != nil {
				t.Fatal(err)
			}
			if err := os.Symlink(backing, saved); err != nil {
				t.Fatal(err)
			}
			if _, err := adapter.Receipt("alice", "assessment", run.ID); !errors.Is(err, errAPIRejected) {
				t.Fatal("receipt symlink accepted")
			}
		})
	}
}
