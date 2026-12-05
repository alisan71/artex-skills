// Package sandbox extension for the pinned ARTEX runner. The caller supplies
// the authenticated principal and a trusted, redacted producer attestation.
package sandbox

import (
	"bytes"
	"context"
	"crypto/hmac"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"syscall"
	"time"
	"unicode/utf8"
)

const apiEvidenceLimit = 256 << 10

var apiAlias = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$`)
var apiSHA = regexp.MustCompile(`^[a-f0-9]{64}$`)

var apiModes = map[string]bool{
	"api-coverage-analyzer": true, "api-test-case-generator": true,
	"api-authorization-auditor": true, "stateful-api-workflow-tester": true,
	"api-regression-completion-auditor": true,
}

var errAPIRejected = errors.New("API evidence request rejected")

// APIEvidenceAdapter is configured by the service with private directories,
// authenticated assessment ownership, and a key shared only with a reviewed
// evidence producer. Neither the worker nor assessment owners hold the key.
type APIEvidenceAdapter struct {
	client              *Client
	workspace, receipts string
	owners              map[string]string
	producerKey         []byte
	slot                chan struct{}
}

type APIEvidenceRef struct {
	Producer string `json:"producer"`
	Source   string `json:"source"`
	Index    int    `json:"record_index"`
}

// APIEvidenceInput is signed by a trusted producer after redaction and
// source-evidence verification. Bindings describe the scope of the invocation.
type APIEvidenceInput struct {
	Assessment         string           `json:"assessment_id"`
	Owner              string           `json:"owner"`
	Target             string           `json:"target"`
	Skill              string           `json:"skill"`
	Scenario           string           `json:"scenario_id,omitempty"`
	Operation          string           `json:"endpoint_id,omitempty"`
	Evidence           []APIEvidenceRef `json:"evidence,omitempty"`
	ProducerID         string           `json:"producer_id,omitempty"`
	ProducerKeyID      string           `json:"producer_key_id,omitempty"`
	ProducerVersion    string           `json:"producer_version,omitempty"`
	ProducerProvenance string           `json:"producer_provenance,omitempty"`
	EvidenceType       string           `json:"evidence_type,omitempty"`
	InputSHA           string           `json:"input_sha256"`
}

type APIEvidenceRun struct {
	APIEvidenceInput
	ID                 string     `json:"execution_id"`
	Started            time.Time  `json:"started_at"`
	Finished           time.Time  `json:"finished_at"`
	Status             string     `json:"status"`
	ExitCode           int        `json:"exit_code"`
	OutputSHA          string     `json:"output_sha256,omitempty"`
	Assertions         []string   `json:"assertions,omitempty"`
	ScenarioStatus     string     `json:"scenario_status,omitempty"`
	ScenarioAssertions []string   `json:"scenario_assertions,omitempty"`
	CleanupPending     bool       `json:"cleanup_pending,omitempty"`
	RecoveredAt        *time.Time `json:"recovered_at,omitempty"`
}

func NewAPIEvidenceAdapter(client *Client, workspace, receipts string, owners map[string]string, key []byte) (*APIEvidenceAdapter, error) {
	if client == nil || len(key) < 32 || !filepath.IsAbs(workspace) || !filepath.IsAbs(receipts) {
		return nil, errAPIRejected
	}
	for _, dir := range []string{workspace, receipts} {
		canonical, err := filepath.EvalSymlinks(dir)
		if err != nil || canonical != filepath.Clean(dir) {
			return nil, errAPIRejected
		}
		info, err := os.Stat(dir)
		if err != nil || !info.IsDir() || info.Mode().Perm()&0077 != 0 {
			return nil, errAPIRejected
		}
	}
	for _, pair := range [][2]string{{workspace, receipts}, {receipts, workspace}} {
		relative, err := filepath.Rel(pair[0], pair[1])
		if err != nil || (relative != ".." && !strings.HasPrefix(relative, "../")) {
			return nil, errAPIRejected
		}
	}
	copyOwners := make(map[string]string, len(owners))
	for assessment, owner := range owners {
		if !apiAlias.MatchString(assessment) || !apiAlias.MatchString(owner) {
			return nil, errAPIRejected
		}
		copyOwners[assessment] = owner
	}
	return &APIEvidenceAdapter{client, workspace, receipts, copyOwners, bytes.Clone(key), make(chan struct{}, 1)}, nil
}

func apiDigest(data []byte) string {
	sum := sha256.Sum256(data)
	return hex.EncodeToString(sum[:])
}

func apiMAC(key []byte, purpose string, body []byte) []byte {
	mac := hmac.New(sha256.New, key)
	mac.Write([]byte(purpose + "\x00"))
	mac.Write(body)
	return mac.Sum(nil)
}

func apiAttestation(key []byte, input APIEvidenceInput) []byte {
	body, _ := json.Marshal(input)
	return apiMAC(key, "artex-api-evidence-producer/v1", body)
}

func apiJSONValue(dec *json.Decoder, depth int) (any, error) {
	if depth > 32 {
		return nil, errAPIRejected
	}
	token, err := dec.Token()
	if err != nil {
		return nil, err
	}
	switch token {
	case json.Delim('{'):
		object := make(map[string]any)
		for dec.More() {
			key, err := dec.Token()
			name, ok := key.(string)
			if err != nil || !ok {
				return nil, errAPIRejected
			}
			if _, duplicate := object[name]; duplicate {
				return nil, errAPIRejected
			}
			value, err := apiJSONValue(dec, depth+1)
			if err != nil {
				return nil, err
			}
			object[name] = value
		}
		_, err = dec.Token()
		return object, err
	case json.Delim('['):
		array := []any{}
		for dec.More() {
			value, err := apiJSONValue(dec, depth+1)
			if err != nil {
				return nil, err
			}
			array = append(array, value)
		}
		_, err = dec.Token()
		return array, err
	default:
		return token, nil
	}
}

func apiEnvelope(raw []byte, scope APIEvidenceInput) (map[string]any, error) {
	if len(raw) > apiEvidenceLimit || !utf8.Valid(raw) || !json.Valid(raw) {
		return nil, errAPIRejected
	}
	dec := json.NewDecoder(bytes.NewReader(raw))
	dec.UseNumber()
	value, err := apiJSONValue(dec, 1)
	doc, ok := value.(map[string]any)
	if err != nil || !ok || doc["schema_version"] != "api-testing/1.0" ||
		doc["redaction"] != "allowlisted-metadata" || doc["assessment_id"] != scope.Assessment ||
		doc["target"] != scope.Target {
		return nil, errAPIRejected
	}
	return doc, nil
}

func (a *APIEvidenceAdapter) owned(principal, assessment string) bool {
	return principal != "" && a.owners[assessment] == principal
}

// A batch receipt only attests runner completion. Scenario receipts additionally
// bind the named execution result to the signed endpoint and evidence pointers.
func apiBindScenario(raw []byte, input APIEvidenceInput) (string, []string, error) {
	if input.Scenario == "" {
		return "", nil, nil
	}
	var result struct {
		Executions []struct {
			ID         string           `json:"scenario_id"`
			Operation  string           `json:"endpoint_id"`
			Status     string           `json:"status"`
			Assertions []string         `json:"assertions"`
			Evidence   []APIEvidenceRef `json:"evidence"`
		} `json:"executions"`
	}
	if json.Unmarshal(raw, &result) != nil {
		return "", nil, errAPIRejected
	}
	for i := len(result.Executions) - 1; i >= 0; i-- {
		execution := result.Executions[i]
		if execution.ID != input.Scenario || execution.Operation != input.Operation {
			continue
		}
		if len(execution.Evidence) == 0 || !slices.Equal(execution.Evidence, input.Evidence) {
			return "", nil, errAPIRejected
		}
		switch execution.Status {
		case "VERIFIED":
			if len(execution.Assertions) == 0 || slices.ContainsFunc(execution.Assertions, func(value string) bool { return value != "PASS" }) {
				return "", nil, errAPIRejected
			}
			return execution.Status, execution.Assertions, nil
		case "FAILED", "UNKNOWN", "EXECUTED":
			return execution.Status, nil, nil
		}
		return "", nil, errAPIRejected
	}
	return "", nil, errAPIRejected
}

// Execute stages an immutable copy under a fresh runner task. It persists a
// digest-only receipt, and returns validated stdout without retaining the body.
func (a *APIEvidenceAdapter) Execute(ctx context.Context, principal string, input APIEvidenceInput,
	attestation, artifact []byte) (APIEvidenceRun, []byte, error) {
	if input.ProducerID != "" || input.ProducerKeyID != "" || input.ProducerVersion != "" ||
		input.ProducerProvenance != "" || input.EvidenceType != "" ||
		!hmac.Equal(attestation, apiAttestation(a.producerKey, input)) {
		return APIEvidenceRun{}, nil, errAPIRejected
	}
	return a.execute(ctx, principal, input, artifact, nil)
}

func (a *APIEvidenceAdapter) execute(ctx context.Context, principal string, input APIEvidenceInput,
	artifact []byte, admit func() error) (APIEvidenceRun, []byte, error) {
	var receipt APIEvidenceRun
	if !a.owned(principal, input.Assessment) || principal != input.Owner ||
		!apiModes[input.Skill] || !apiAlias.MatchString(input.Target) ||
		len(artifact) > apiEvidenceLimit || len(input.Evidence) > 64 {
		return receipt, nil, errAPIRejected
	}
	artifact = bytes.Clone(artifact)
	if apiDigest(artifact) != input.InputSHA ||
		(input.Scenario != "" && (!apiSHA.MatchString(input.Scenario) ||
			!apiSHA.MatchString(input.Operation) || input.Skill != "api-coverage-analyzer")) ||
		(input.Operation != "" && !apiSHA.MatchString(input.Operation)) {
		return receipt, nil, errAPIRejected
	}
	for _, ref := range input.Evidence {
		if !apiAlias.MatchString(ref.Producer) || !apiAlias.MatchString(ref.Source) ||
			ref.Index < 0 || ref.Index > 1_000_000 {
			return receipt, nil, errAPIRejected
		}
	}
	if _, err := apiEnvelope(artifact, input); err != nil {
		return receipt, nil, err
	}

	select {
	case a.slot <- struct{}{}:
		defer func() { <-a.slot }()
	case <-ctx.Done():
		return receipt, nil, ctx.Err()
	}
	if err := ctx.Err(); err != nil {
		return receipt, nil, err
	}
	if admit != nil {
		if err := admit(); err != nil {
			return receipt, nil, err
		}
	}
	input.Evidence = append([]APIEvidenceRef(nil), input.Evidence...)
	random := make([]byte, 16)
	if _, err := io.ReadFull(rand.Reader, random); err != nil {
		return receipt, nil, errAPIRejected
	}
	id := "api-" + hex.EncodeToString(random)
	receipt = APIEvidenceRun{APIEvidenceInput: input, ID: id, Started: time.Now().UTC(),
		Status: "INTERRUPTED", ExitCode: -1, CleanupPending: true}
	if err := a.persist(receipt); err != nil {
		return APIEvidenceRun{}, nil, err
	}
	stage := filepath.Join(a.workspace, id)
	if err := os.Mkdir(stage, 0755); err != nil {
		return receipt, nil, errAPIRejected
	}
	startedRunner := false
	defer func() {
		if !startedRunner {
			os.RemoveAll(stage)
		}
	}()
	if err := os.Chmod(stage, 0755); err != nil {
		return receipt, nil, errAPIRejected
	}
	path := filepath.Join(stage, "input.json")
	staged, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0644)
	if err != nil {
		return receipt, nil, errAPIRejected
	}
	_, writeErr := staged.Write(artifact)
	closeErr := staged.Close()
	if writeErr != nil || closeErr != nil {
		return receipt, nil, errAPIRejected
	}
	if err := os.Chmod(path, 0644); err != nil {
		return receipt, nil, errAPIRejected
	}
	runCtx, cancel := context.WithTimeout(ctx, 25*time.Second)
	defer cancel()
	startedRunner = true
	response, runErr := a.client.Exec(runCtx, id, ExecRequest{Workdir: "/workspace", TimeoutMS: 10000,
		Argv: []string{"/usr/local/bin/python", "-IBS", "/fixture/tools/evidence/api_testing.py",
			input.Skill, "--staged", "input.json"}})
	receipt.Finished = time.Now().UTC()
	cleanupCtx, cleanupCancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cleanupCancel()
	_, cleanupErr := a.client.Delete(cleanupCtx, id)
	if errors.Is(cleanupErr, ErrNotFound) {
		cleanupErr = nil
	}
	var stageErr error
	if cleanupErr == nil {
		stageErr = os.RemoveAll(stage)
	}
	receipt.CleanupPending = cleanupErr != nil || stageErr != nil
	var output []byte
	if runErr == nil {
		receipt.ExitCode = response.ExitCode
		switch {
		case response.TimedOut:
		case response.ExitCode != 0 || response.Truncated || response.Stderr != "":
			receipt.Status = "FAILED"
		default:
			raw := []byte(response.Stdout)
			doc, err := apiEnvelope(raw, input)
			status, assertions, boundErr := apiBindScenario(raw, input)
			if err != nil || boundErr != nil || doc["skill"] != input.Skill {
				receipt.Status = "FAILED"
			} else if cleanupErr == nil && stageErr == nil {
				receipt.Status = "COMPLETED"
				receipt.OutputSHA = apiDigest(raw)
				receipt.Assertions = []string{"runner-output-envelope-valid"}
				receipt.ScenarioStatus, receipt.ScenarioAssertions = status, assertions
				output = raw
			}
		}
	}
	if err := a.persist(receipt); err != nil {
		return APIEvidenceRun{}, nil, err
	}
	if cleanupErr != nil || stageErr != nil {
		return receipt, nil, errAPIRejected
	}
	return receipt, output, nil
}

type apiSealedReceipt struct {
	Body json.RawMessage `json:"body"`
	MAC  []byte          `json:"mac"`
}

func (a *APIEvidenceAdapter) persist(receipt APIEvidenceRun) error {
	body, err := json.Marshal(receipt)
	if err != nil {
		return errAPIRejected
	}
	seal := apiSealedReceipt{body, apiMAC(a.producerKey, "artex-api-evidence-receipt/v1", body)}
	file, err := os.CreateTemp(a.receipts, ".receipt-")
	if err != nil {
		return errAPIRejected
	}
	defer os.Remove(file.Name())
	encodeErr := json.NewEncoder(file).Encode(seal)
	syncErr := file.Sync()
	closeErr := file.Close()
	if encodeErr != nil || syncErr != nil || closeErr != nil ||
		os.Rename(file.Name(), filepath.Join(a.receipts, receipt.ID+".json")) != nil {
		return errAPIRejected
	}
	dir, err := os.Open(a.receipts)
	if err != nil {
		return errAPIRejected
	}
	defer dir.Close()
	return dir.Sync()
}

func (a *APIEvidenceAdapter) Receipt(principal, assessment, id string) (APIEvidenceRun, error) {
	var receipt APIEvidenceRun
	if !a.owned(principal, assessment) || !apiAlias.MatchString(id) {
		return receipt, errAPIRejected
	}
	fd, err := syscall.Open(filepath.Join(a.receipts, id+".json"), syscall.O_RDONLY|syscall.O_NOFOLLOW|syscall.O_NONBLOCK, 0)
	if err != nil {
		return receipt, errAPIRejected
	}
	file := os.NewFile(uintptr(fd), id)
	defer file.Close()
	info, err := file.Stat()
	if err != nil || !info.Mode().IsRegular() {
		return receipt, errAPIRejected
	}
	raw, err := io.ReadAll(io.LimitReader(file, apiEvidenceLimit+1))
	var seal apiSealedReceipt
	if err != nil || len(raw) > apiEvidenceLimit || json.Unmarshal(raw, &seal) != nil ||
		!hmac.Equal(seal.MAC, apiMAC(a.producerKey, "artex-api-evidence-receipt/v1", seal.Body)) ||
		json.Unmarshal(seal.Body, &receipt) != nil || receipt.Assessment != assessment ||
		receipt.Owner != principal || receipt.ID != id {
		return APIEvidenceRun{}, errAPIRejected
	}
	return receipt, nil
}
