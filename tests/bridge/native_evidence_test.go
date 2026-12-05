// Copy into the pinned sandbox package. Uses the real DockerBackend with
// a network-inert fixture sidecar and a synthetic evidence-only worker.
package sandbox

import (
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func verifiedEvidenceResponse(res ExecResponse) ([32]byte, error) {
	var projection struct {
		Schema    string            `json:"schema_version"`
		Redaction string            `json:"redaction"`
		Records   []json.RawMessage `json:"records"`
	}
	digest := sha256.Sum256([]byte(res.Stdout))
	if res.ExitCode != 0 || res.TimedOut || res.Truncated || res.Stderr != "" ||
		json.Unmarshal([]byte(res.Stdout), &projection) != nil ||
		projection.Schema != "1.0" || projection.Redaction != "allowlisted-metadata" ||
		len(projection.Records) != 1 {
		return digest, errors.New("invalid fixture response")
	}
	return digest, nil
}

func TestNativeEvidenceLifecycle(t *testing.T) {
	image, fixture := os.Getenv("ARTEX_NATIVE_FIXTURE_IMAGE"), os.Getenv("ARTEX_NATIVE_HAR")
	if image == "" || fixture == "" {
		t.Skip("requires disposable fixture image and synthetic HAR")
	}
	root, err := os.MkdirTemp("/tmp", "artex-p5-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(root) })
	suffix := filepath.Base(root)
	a, b := suffix+"-a", suffix+"-b"
	workspace, audit := filepath.Join(root, "tasks"), filepath.Join(root, "audit")
	cfg := DockerConfig{SocketPath: "/var/run/docker.sock", WorkerImage: image, ProxyImage: image,
		WorkspaceRoot: workspace, HostWorkspaceRoot: workspace, AuditRoot: audit, HostAuditRoot: audit,
		TaskNetPrefix: suffix + "-", EgressNet: suffix + "-egress"}
	backend := NewDockerBackend(cfg)
	t.Cleanup(func() {
		for _, id := range []string{a, b} {
			ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
			if err := backend.Delete(ctx, id); err != nil && !errors.Is(err, ErrNotFound) {
				t.Error("task cleanup failed:", err)
			}
			cancel()
		}
		ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
		defer cancel()
		backend.removeNetwork(ctx, cfg.EgressNet)
	})
	raw, err := os.ReadFile(fixture)
	if err != nil {
		t.Fatal("fixture unavailable")
	}
	for _, id := range []string{a, b} {
		dir := filepath.Join(workspace, id)
		if err := os.MkdirAll(dir, 0755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(dir, "input.json"), raw, 0644); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(dir, id+".marker"), []byte("synthetic"), 0644); err != nil {
			t.Fatal(err)
		}
		for _, name := range []string{"input.json", id + ".marker"} {
			if err := os.Chmod(filepath.Join(dir, name), 0644); err != nil {
				t.Fatal(err)
			}
		}
		if err := os.Chmod(dir, 0755); err != nil {
			t.Fatal(err)
		}

	}
	runner, err := NewRunnerServer("disposable-fixture-key", "phase5", backend)
	if err != nil {
		t.Fatal(err)
	}
	handler := httptest.NewServer(runner.Handler())
	defer handler.Close()
	ctx, cancel := context.WithTimeout(context.Background(), 90*time.Second)
	defer cancel()
	cl := NewClient(handler.URL, "disposable-fixture-key")
	run := func(id string, ms int, argv ...string) ExecResponse {
		t.Helper()
		res, err := cl.Exec(ctx, id, ExecRequest{Argv: argv, Workdir: "/workspace", TimeoutMS: ms})
		if err != nil {
			t.Fatal("native exec:", err)
		}
		return res
	}
	worker := []string{"/usr/local/bin/python", "-IBS", "/fixture/tools/evidence/har_pipeline.py", "/fixture/har", "/fixture/dep", "input.json"}
	noToken := NewClient(handler.URL, "")
	if _, err := noToken.Exec(ctx, a, ExecRequest{Argv: worker, Workdir: "/workspace", TimeoutMS: 10000}); !errors.Is(err, ErrUnauthorized) {
		t.Fatal("runner accepted missing service token")
	}

	var previous string
	for _, pair := range [][2]string{{a, b}, {b, a}} {
		res := run(pair[0], 10000, worker...)
		digest, err := verifiedEvidenceResponse(res)
		if err != nil {
			t.Fatalf("native fixture failed: exit=%d, timeout=%v, truncated=%v", res.ExitCode, res.TimedOut, res.Truncated)
		}
		if previous != "" && digest != sha256.Sum256([]byte(previous)) {
			t.Fatal("fixture result integrity mismatch")
		}
		if previous != "" && res.Stdout != previous {
			t.Fatal("projection differs between tasks")
		}
		previous = res.Stdout
		probe := fmt.Sprintf("from pathlib import Path; assert Path(%q).is_file(); assert not Path(%q).exists(); assert not Path(%q).exists()", pair[0]+".marker", pair[1]+".marker", "../"+pair[1]+"/"+pair[1]+".marker")
		if run(pair[0], 5000, "/usr/local/bin/python", "-I", "-c", probe).ExitCode != 0 {
			t.Fatal("workspace boundary failed")
		}
	}
	if res := run(a, 5000, "/usr/local/bin/python", "-I", "-c", "print('x' * 1100000)"); !res.Truncated || len(res.Stdout) > MaxOutputBytes {
		t.Fatal("missing truncation")
	}
	if res := run(a, 200, "/usr/local/bin/python", "-I", "-c", "import time; time.sleep(20)"); !res.TimedOut {
		t.Fatal("missing timeout")
	}
	for _, fragment := range []string{"{", `{"schema_version":"0.0","records":[]}`} {
		res := run(a, 5000, "/usr/local/bin/python", "-I", "-c", fmt.Sprintf("print(%q)", fragment))
		if res.ExitCode != 0 {
			t.Fatal("synthetic malformed response did not reach validator")
		}
		if _, err := verifiedEvidenceResponse(res); err == nil {
			t.Fatal("invalid fixture JSON was accepted")
		}
	}

	if res, err := cl.Delete(ctx, a); err != nil || !res.Deleted {
		t.Fatal("task deletion failed:", err)
	}
	if res := run(b, 10000, worker...); res.ExitCode != 0 || strings.TrimSpace(res.Stdout) != strings.TrimSpace(previous) {
		t.Fatal("sibling task changed after deletion")
	}
}
