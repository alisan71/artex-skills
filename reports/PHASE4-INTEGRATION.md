# Phase 4 integration

Phase 4 continued from `f25ede162cacd4565717e8e6acbd295446c24939`. Its published checksums, manifest and summary were reconciled before work. The existing evidence projection and its operation identity code were unchanged.

| Layer | Tests | Result |
|---|---:|---|
| Pinned Norma v0.4.13 at `ab72477cc131c52c93dc843f4513c8e280a821c8` | 3 | Skill discovery, activation and MCP metadata parsing passed. An MCP route was never invoked. |
| Pinned ARTEX at `0c818cad9d1814454114454a7bafb90535301d85` | 5 | HTTP authentication and endpoints using a fake backend, client cancellation, environment checks, scope validation and a Docker-stream output cap passed. |
| Pinned ARTEX HTTP client and handler with the authored fixed-task backend | 1 | Accepted the authorized synthetic request, rejected missing credentials and a different task identifier, invoked the HAR worker, and returned deterministic structured output. |
| Python tests including the Docker-hosted evidence pipeline | 17 | 8 Phase 3 regressions and 9 Phase 4 tests passed. |

The end-to-end fixture used exact Haralyzer source blobs from the manifest and Python dateutil 2.9.0.post0 and six 1.17.0. The container ran as UID/GID 10001 with network disabled, read-only mounts, no capabilities, and no privilege escalation. The audited HAR worker disabled socket and subprocess creation before imports. It used one reviewed synthetic host and route mapping. Credential-like sentinel values were generated only in the disposable test, then placed in the request URL, headers, request body and response. Two runs produced byte-identical JSON and one endpoint record with two evidence references. The test also denied access after removing input read permissions. No validated authentication state was inferred from header presence.

The bounded collector rejected timeout, excessive stdout and stderr, incomplete JSON, nonzero exits and unexpected stderr. It published output only on successful schema-envelope validation. Fixtures checked cleanup, link and traversal rejection, malformed or oversized inputs and nested SBOM objects. The original container probe encountered a code-mount permission error before the disposable worker files were staged with explicit modes. The subsequent suite passed.

This integrates the actual pinned runner HTTP contract with a fixed test backend. The Docker-hosted pipeline test used the Docker CLI directly for the restricted worker. Full ARTEX backend creation, management-layer artifact authorization, shared mount behavior and panel capture remain unvalidated. Native compatibility remains unverified. Postman and OpenAPI toolchains were deferred.

## Reproduce

Prepare exact Haralyzer package files and the Phase 3 hashed wheels outside the repository. Then run:

```sh
ARTEX_HAR_SOURCE=/path/to/haralyzer-source \
ARTEX_HAR_DEPS=/path/to/verified-wheel-files-extracted \
python -m unittest discover -s tests -v
```

The test needs a local Docker daemon and the digest-pinned Python image named in the test. It stages only the worker, projection, manifest and requested dependencies. No fixture payload needs to be committed.

For the pinned Go tests, use Go 1.26.11, verify dependencies with `go mod verify`, then disable module downloads with `GOPROXY=off`. Copy the original [test bridge](../tests/bridge/evidence_contract_test.go) to the pinned ARTEX checkout’s sandbox package. Set `ARTEX_FIXTURE_PYTHON` to an absolute Python executable, `ARTEX_FIXTURE_REPO` to this repository, and use the two Haralyzer environment variables above. The selected test names are recorded in [the results](../evidence/PHASE4-FIXTURE-RESULTS.json).
