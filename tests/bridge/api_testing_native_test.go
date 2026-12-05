// Copy into the pinned ARTEX sandbox package for the disposable runner test.
package sandbox

import (
	"context"
	"encoding/json"
	"errors"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"
	"time"
)

func TestNativeAPITestingEvidence(t *testing.T) {
	image := os.Getenv("ARTEX_API_FIXTURE_IMAGE")
	if image == "" {
		t.Skip("requires disposable API evidence fixture image")
	}
	root, err := os.MkdirTemp("/tmp", "artex-api-fixture-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(root) })
	id := filepath.Base(root)
	workspace, audit := filepath.Join(root, "tasks"), filepath.Join(root, "audit")
	cfg := DockerConfig{SocketPath: "/var/run/docker.sock", WorkerImage: image, ProxyImage: image,
		WorkspaceRoot: workspace, HostWorkspaceRoot: workspace, AuditRoot: audit, HostAuditRoot: audit,
		TaskNetPrefix: id + "-", EgressNet: id + "-egress"}
	backend := NewDockerBackend(cfg)
	t.Cleanup(func() {
		ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
		defer cancel()
		if err := backend.Delete(ctx, id); err != nil && !errors.Is(err, ErrNotFound) {
			t.Error("task cleanup failed:", err)
		}
		backend.removeNetwork(ctx, cfg.EgressNet)
	})
	stage := filepath.Join(workspace, id)
	if err := os.MkdirAll(stage, 0755); err != nil {
		t.Fatal(err)
	}
	input := []byte(`{"schema_version":"api-testing/1.0","assessment_id":"fixture","target":"isolated","redaction":"allowlisted-metadata","operations":[{"method":"GET","path":"/widgets"}]}`)
	if err := os.WriteFile(filepath.Join(stage, "input.json"), input, 0644); err != nil {
		t.Fatal(err)
	}
	for path, mode := range map[string]os.FileMode{stage: 0755, filepath.Join(stage, "input.json"): 0644} {
		if err := os.Chmod(path, mode); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.Symlink("input.json", filepath.Join(stage, "link.json")); err != nil {
		t.Fatal(err)
	}
	runner, err := NewRunnerServer("disposable-fixture-key", "api-testing-fixture", backend)
	if err != nil {
		t.Fatal(err)
	}
	server := httptest.NewServer(runner.Handler())
	defer server.Close()
	client := NewClient(server.URL, "disposable-fixture-key")
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	run := func(name string) ExecResponse {
		t.Helper()
		res, err := client.Exec(ctx, id, ExecRequest{Workdir: "/workspace", TimeoutMS: 10000,
			Argv: []string{"/usr/local/bin/python", "-IBS", "/fixture/tools/evidence/api_testing.py",
				"api-coverage-analyzer", "--staged", name}})
		if err != nil {
			t.Fatal("runner exec:", err)
		}
		if res.TimedOut || res.Truncated || res.Stderr != "" {
			t.Fatalf("unexpected runner flags: timeout=%v, truncated=%v, stderr=%d bytes",
				res.TimedOut, res.Truncated, len(res.Stderr))
		}
		return res
	}
	var report struct {
		Schema   string `json:"schema_version"`
		Coverage []struct {
			Status string `json:"execution_status"`
		} `json:"coverage"`
	}
	first := run("input.json")
	if first.ExitCode != 0 || json.Unmarshal([]byte(first.Stdout), &report) != nil ||
		report.Schema != "api-testing/1.0" || len(report.Coverage) != 1 ||
		report.Coverage[0].Status != "NOT_TESTED" {
		t.Fatal("invalid API evidence response")
	}
	if repeated := run("input.json"); repeated.ExitCode != 0 || repeated.Stdout != first.Stdout {
		t.Fatal("non-deterministic runner response")
	}
	for _, name := range []string{"link.json", "../input.json"} {
		if rejected := run(name); rejected.ExitCode != 2 || rejected.Stdout != "{\"error\":\"invalid_api_evidence\"}\n" {
			t.Fatal("invalid staged name accepted")
		}
	}
}
