# Native API evidence adapter

Copy [api_evidence.go](api_evidence.go) into the `sandbox` package of BaaRai/ARTEX at `0c818cad9d1814454114454a7bafb90535301d85`. The adapter uses the existing runner client and task API. The worker image must include the fixed CLI and existing libseccomp guard. No new Skill registrations or runner protocol changes are required.

## Service boundary

Initialize `NewAPIEvidenceAdapter` with the existing runner client, a service-owned workspace root used by DockerBackend, a separate private receipt directory, the assessment-owner map from a trusted source, and a dedicated producer key. The adapter copies the ownership map at construction. The service must recreate it when ownership changes. Both directories must be absolute, private, nonoverlapping paths with no symlink components. Restrict the runner bearer credential and directories to the trusted service. The task worker receives only its own execution directory and has no access to the receipt directory.

`Execute` receives the authenticated service principal, producer scope, a detached HMAC-SHA-256, and the exact redacted artifact bytes. Never derive the authenticated principal from the artifact or its request metadata. A trusted producer must independently associate observations with the right assessment and actual execution, then redact the content before signing. Canonical encoding is Go `json.Marshal` of `APIEvidenceInput`. The HMAC input is the UTF-8 string `artex-api-evidence-producer/v1`, a NUL byte, and that encoding. Include the SHA-256 digest of the exact artifact bytes in the signed fields. Both the key and signing interface must remain inaccessible to owners and workers. A signed artifact is an attestation from this producer, so a process with the producer key can vouch for observations. Integration must use a reviewed source for the attestations.

The adapter rejects unauthenticated ownership, scope mismatch, unsigned or altered content, oversized payloads, duplicate keys, invalid UTF-8, excessive depth, and malformed envelopes before staging. Each call creates a random task directory and fixed `input.json`. Direct runner invocation still depends on service-token protection. When a worker exits abnormally or cleanup fails, the adapter withholds passing assertions and usable stdout. The bounded worker deadline and the service timeout apply independently.

The adapter seals receipts in the private store using an HMAC in its own domain. `Receipt` checks ownership and rejects symlinks, invalid IDs and modified files. Durable receipts consist of approved aliases, digests, pointers, runner state, timestamps, and enumerated assertions. The adapter writes an interrupted receipt before invoking the runner and atomically finalizes it after cleanup. Input content and stdout are not copied to the receipt store. For direct scenario binding, set `Scenario` and `Operation` on an analyzer invocation and supply the exact normalized evidence pointer list returned by the analyzer. The adapter checks the matching record and persists its verified assertions separately from its own runner-envelope check. A batch or other mode receipt attests the invocation and output digest. It does not award scenario credit.

The fixture validates the trusted service boundary. Deployment still needs a panel authentication and assessment-owner source, a trusted producer connected to the application test harness, and a protected durable receipt directory. Worker cancellation cleanup was tested through the adapter's runner protocol; orphan reaping after a service-process or host crash requires a service lifecycle policy. The fixture never contacts an assessment target outside loopback.

## Reproduction

From the repository, copy the adapter and the two native Go test files into the sandbox package in the scratch ARTEX checkout. Create the fixture image context using the seven Python modules listed below, plus [Dockerfile.api-fixture](../../tests/bridge/Dockerfile.api-fixture) as `Dockerfile`. Use Go 1.26.11 with the pinned ARTEX module checksums.

```bash
repo=/workspace/artex-skills
runner=/tmp/artex-runner-review
image=/tmp/artex-api-image
mkdir -p "$image/tools/evidence"
cp "$repo"/tools/evidence/{api_testing,api_inventory,api_coverage,api_quality,api_review,project,har_pipeline}.py "$image/tools/evidence/"
cp "$repo/tests/bridge/Dockerfile.api-fixture" "$image/Dockerfile"
cp "$repo/integrations/artex/api_evidence.go" "$repo"/tests/bridge/api*test.go "$runner/sandbox/"
cd "$runner"
go mod verify
CGO_ENABLED=0 GOPROXY=off go build -buildvcs=false -o "$image/artex-exec-wrap" ./cmd/artex-exec-wrap
docker --host=unix:///var/run/docker.sock build --network none -t artex-api-fixture:phase2 "$image"
ARTEX_API_FIXTURE_IMAGE=artex-api-fixture:phase2 GOPROXY=off \
  go test -buildvcs=false -count=1 -v ./sandbox \
  -run '^Test(NativeAPI(TestingEvidence|EvidenceAcceptance)|APIEvidenceReceiptInterruption)$'
```

The acceptance fixture stages valid and invalid semantic inputs through every mode, checks a second deterministic invocation, and verifies owner isolation and durable receipt binding. The companion native test exercises malformed, oversized, duplicate-key, link, and traversal inputs by reaching the actual worker. A local HTTP test doubles the runner to exercise timeout, truncation, foreign stdout, and receipt symlink handling. The synthetic API uses a real loopback HTTP server, two tenant contexts, reader and editor roles, an owned resource, controlled errors, and reversible state transitions. Metrics are calculated against the declared fixture requirements, with a health operation deliberately left untested.

The adapter and new tests are original source and use the Go standard library with the existing ARTEX client. No ARTEX code was copied into this repository. The test image continues to use the previously pinned Python digest. Existing license and provenance decisions are preserved. The repository has no root license grant for external redistribution of this new source.

## Acceptance measurements

| Metric | Verified synthetic result |
| --- | ---: |
| Discovered operations | 3 / 3 |
| Operations with recorded executions | 2 / 3 |
| Required scenarios with passing assertions | 2 / 3 |
| Exercised parameters | 2 / 3 |
| Authorization checks with verified outcomes | 1 / 1 |
| Verified workflow transitions | 2 / 2 |
| Verified cleanup | 1 / 1 |
| Historical test scenarios rerun with fresh evidence | 1 / 1 |

The health operation and optional view parameter were deliberately omitted. The regression and completion report retained the missing health requirement. Application requests were driven by the isolated fixture harness. The actual ARTEX worker processes saved observations with networking disabled by the Skill boundary.
