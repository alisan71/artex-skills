# Phase 5 native integration

**Partial.** The pinned ARTEX DockerBackend processed synthetic HAR in actual task worker containers. This verifies a runner and worker slice of the lifecycle. The panel, its database-backed task records and per-person artifact ownership were outside the runtime test.

## Pinned implementation

- ARTEX community build `0c818cad9d1814454114454a7bafb90535301d85`. The bridge builds its exact Go execution wrapper and instantiates its actual DockerBackend and runner HTTP handler.
- Norma v0.4.13, `ab72477cc131c52c93dc843f4513c8e280a821c8`. Phase 4 tested discovery and activation. Phase 5 invokes the evidence worker directly through the runner, so it does not revalidate skill activation or invoke model-backed planning.
- Haralyzer `29ffe0d2e26dc97b2adaa329328beb228ba8c356` and the Phase 3 pinned wheels. Worker base image is pinned by digest in the fixture Dockerfile. The disposable sidecar sleeps and exposes no proxy service. The test makes no external target requests.

## Lifecycle evidence

| Boundary | Observed in Phase 5 | Remaining |
|---|---|---|
| Task creation and ownership | Runner lazily provisioned two actual Docker workers under separate synthetic task IDs. A request missing the service token was rejected. | Panel task creation, per-principal ownership, unknown task authorization and identifier replay. |
| Artifact staging and isolation | The test operator placed a synthetic HAR in each temporary task directory. Each worker could process its own HAR and see its own marker. Neither worker could see the other task's marker through the worker mount. | Ownership-checked upload, stored-artifact overwrite prevention and stale references at the panel API. |
| Execution and retrieval | Actual runner returned the v1.0 projection. Outputs matched across tasks and the harness checked their SHA-256 digests. The harness rejected malformed JSON and an invalid schema version returned with a successful child exit. | Durable execution and artifact identities, execution timestamps and authorized result retrieval from the panel. |
| Failure modes | Actual runner reported timeout for an overlong worker command and truncation for stdout over its limit. Phase 4 Python regressions also verified stdout and stderr bounds and partial-output rejection in the independent collector. | Separate panel-side cancellation, persisted failure state, and replay rejection under concurrent executions. |
| Cleanup | Actual runner deleted task A. Task B still processed its own HAR. Coverage includes fixture teardown and container cleanup checks. | Panel database/file rollback and cleanup across concurrent retry, cancellation or failure. |

The initial real-backend run failed because the worker could not read staged input. The fixture now sets explicit file and directory permissions. The synthetic grant applies only inside the disposable test root. This is not a proposed production artifact permission model.

## Source trace

The panel registers authenticated task creation and retrieval routes. The manager persists tasks through PostgreSQL, tracks live state and has guarded state transitions. Task deletion stages file operations around the database transaction and finalizes those operations after commit. [Panel routes](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/server.go#L830-L846) · [Task persistence](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/manager.go#L1169-L1185) · [Deletion](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/manager.go#L1747-L1818)

The workspace handlers resolve against a shared data root. A route session check and filesystem root confinement do not themselves establish task ownership or execution binding. Phase 5 did not verify an owner-only artifact API or a persisted structured evidence result contract. Treat both as integration gaps pending independent authorization review. [Permission wrapper](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/routes.go#L30-L56) · [Workspace confinement](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/workspace.go#L174-L191)

The actual Docker path binds each task directory to its worker, launches with bounded execution, demultiplexes output, and maps errors and limits into the runner response. That response is synchronous and is not a persisted evidence artifact. [Worker execution](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/docker.go#L644-L757) · [Runner](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/runner.go#L94-L150)

## Reproduction

Use a disposable local Docker daemon and a scratch checkout at the pinned ARTEX commit. Verify Go dependencies before setting `GOPROXY=off`. Build the audited exec wrapper with `CGO_ENABLED=0 go build -buildvcs=false -o artex-exec-wrap ./cmd/artex-exec-wrap`. Build the [fixture image](../tests/bridge/Dockerfile.native-fixture) with `docker build --network none -t artex-phase5-fixture:local .` using a scratch context with the wrapper, `evidence/SOURCE-MANIFEST.json`, the existing two evidence Python modules under `tools/evidence`, verified Haralyzer source under `har/haralyzer`, and the two verified wheel contents under `dep`. No source snapshots belong in this repository.

Copy [the test](../tests/bridge/native_evidence_test.go) into the pinned checkout's sandbox package. Set `ARTEX_NATIVE_FIXTURE_IMAGE` to the local image and `ARTEX_NATIVE_HAR` to the checked-in synthetic fixture. Run `GOPROXY=off go test -buildvcs=false -count=1 -v ./sandbox -run '^TestNativeEvidenceLifecycle$'`. The [result record](../evidence/PHASE5-RESULTS.json) includes the observed gate outcomes.
