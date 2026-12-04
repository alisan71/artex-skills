// Copy this test into the pinned ARTEX sandbox package for an isolated test.
package sandbox

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"net/http/httptest"
	"os"
	"os/exec"
	"path/filepath"
	"testing"
	"time"
)

type evidenceContractBackend struct {
	Backend
	python, script, upstream, deps, stage string
}

func (b evidenceContractBackend) Exec(ctx context.Context, task string, req ExecRequest) (ExecResponse, error) {
	if task != "evidence-fixture" || req.Workdir != "/workspace" ||
		len(req.Argv) != 1 || req.Argv[0] != "project-synthetic-har" || len(req.Env) != 0 {
		return ExecResponse{}, ErrBadRequest
	}
	ctx, cancel := context.WithTimeout(ctx, 5*time.Second)
	defer cancel()
	command := exec.CommandContext(ctx, b.python, "-IBS", b.script, b.upstream, b.deps, "input.json")
	command.Dir, command.Env = b.stage, []string{}
	// The trusted worker handles a fixed, tiny fixture. Its own input and
	// projection bounds limit output before the response is assembled.
	output, err := command.Output()
	if err != nil {
		return ExecResponse{}, errors.New("fixture worker failed")
	}
	if len(output) > MaxOutputBytes {
		return ExecResponse{Truncated: true}, nil
	}
	return ExecResponse{Stdout: string(output)}, nil
}

func TestEvidenceContractFixture(t *testing.T) {
	python := os.Getenv("ARTEX_FIXTURE_PYTHON")
	research := os.Getenv("ARTEX_FIXTURE_REPO")
	upstream := os.Getenv("ARTEX_HAR_SOURCE")
	deps := os.Getenv("ARTEX_HAR_DEPS")
	if python == "" || research == "" || upstream == "" || deps == "" {
		t.Skip("requires pinned local fixture dependencies")
	}
	source, err := os.ReadFile(filepath.Join(research, "tests/fixtures/har.json"))
	if err != nil {
		t.Fatal("fixture unavailable")
	}
	stage := t.TempDir()
	if err := os.WriteFile(filepath.Join(stage, "input.json"), source, 0600); err != nil {
		t.Fatal("could not stage fixture")
	}
	backend := evidenceContractBackend{
		python: python, script: filepath.Join(research, "tools/evidence/har_pipeline.py"),
		upstream: upstream, deps: deps, stage: stage,
	}
	key := "local-" + filepath.Base(stage)
	handler, err := NewRunnerServer(key, "fixture", backend)
	if err != nil {
		t.Fatal("could not create runner handler")
	}
	server := httptest.NewServer(handler.Handler())
	defer server.Close()
	ctx := context.Background()
	const task = "evidence-fixture"
	request := ExecRequest{Argv: []string{"project-synthetic-har"}, Workdir: "/workspace"}
	if _, err := NewClient(server.URL, "").Exec(ctx, task, request); !errors.Is(err, ErrUnauthorized) {
		t.Fatal("runner accepted an unauthenticated request")
	}
	client := NewClient(server.URL, key)
	if _, err := client.Exec(ctx, "different-task", request); !errors.Is(err, ErrBadRequest) {
		t.Fatal("fixture backend accepted a different task")
	}
	first, err := client.Exec(ctx, task, request)
	if err != nil || first.ExitCode != 0 || first.Truncated || first.TimedOut || first.Stderr != "" {
		t.Fatal("fixture execution failed")
	}
	second, err := client.Exec(ctx, task, request)
	if err != nil || !bytes.Equal([]byte(first.Stdout), []byte(second.Stdout)) {
		t.Fatal("fixture response was not deterministic")
	}
	var projection struct {
		SchemaVersion string            `json:"schema_version"`
		Records       []json.RawMessage `json:"records"`
	}
	if json.Unmarshal([]byte(first.Stdout), &projection) != nil ||
		projection.SchemaVersion != "1.0" || len(projection.Records) != 1 {
		t.Fatal("unexpected structured projection")
	}
}
