# Unified ARTEX Skills integration

## Inventory and scope

The historical checkpoint `ce0f722ee644ad903c5be6e71fbf363e9e7eaec4` contains 35 seed records and nine follow-ups. The current inventory adds BaaRai/Norma, Haralyzer and postman-collection, for 47 records. [Original cohort](../inventory/original-repository-seeds.json) · [Canonical catalog](../inventory/unified-catalog.json)

Current default-branch HEAD resolved for 34 of 35 initial records, eight of nine follow-ups, and all three later dependencies. GitHub REST returned 404 for `trailofbits/claude-skills` and `Autumn-27/ARTEX`. GitHub confirmed both seed redirects, from `AgriciDaniel/claude-cybersecurity` to `AgriciDaniel/pya` and from `frendysanusi/claude-pentest-skills` to `frendysanusi/agent-pentest-skills`. `chu0119/Pojun` and `BaaRai/ARTEX` had newer HEADs than the source-review revisions. Preserve the review pins. [Remote observations](../inventory/remote-head-observations.json)

Recursive Git trees were recovered for all 45 pinned sources, including 3,450 paths named SKILL.md. The path index also lists candidate scripts beneath Skill scripts directories, test and fixture paths, recognized dependency manifests, and notice filenames. These are tree observations. Executability, effective licensing, dependency safety, and compatibility require source review per component. The catalog joins existing inspected file references with commit and hash provenance and leaves unavailable reviews explicit. The 11 historical installed names have unverified source mappings and were not changed. [Pinned tree index](../inventory/pinned-tree-paths.json) · [Source hashes](../evidence/SOURCE-MANIFEST.json) · [ARTEX-Pro source hashes](../evidence/PHASE8-SOURCE-MANIFEST.json)

The 24 classified components include these reviewed entries:

- **Local executable Skills:** API Coverage Analyzer, API Test Case Generator, API Authorization Auditor, Stateful API Workflow Tester and API Regression & Completion Auditor. They share one bounded CLI and use the same staged input format.
- **External executable entries:** Authorization Matrix, Browser Controls, framework patch review, runtime patch review, secret scanner, SBOM checker, oasdiff flatten, Redocly stats, Semgrep SARIF merge, Cloudflare Findings Validator, Cloudflare Coverage Validator, CodeQL database quality and manifest dependency auditor. The catalog records the actual source path and fixture status for each. Some require an upstream CLI host or a dedicated adapter.
- **Libraries:** Haralyzer, postman-collection, SARIF Helpers and SARIF Object Model. Haralyzer and SARIF Helpers have separate local adapters in the reviewed adoption path.
- **Licensed local extraction:** ARTEX-Pro Markdown fences. **Reviewed instructions-only Skill:** report-regressions. Other discovered documents are tree evidence. [Catalog classifications](../inventory/unified-catalog.json)

## Local package and metadata

Run these commands from the integration repository.

```bash
python3 tools/catalog/build.py --check
python3 tools/catalog/build.py --stage-bundle /tmp/artex-skills-bundle
```

Staging requires a new directory. It verifies the committed catalog against the input inventories, checks each payload digest, and copies the five Skill directories, the seven shared Python modules, and the API Testing Evidence contract. Point the pinned Norma loader at the staged `skills` directory. Put the worker payload under `/fixture` in a trusted image. For reproducible fixtures, use the Python image digest in the existing Dockerfile. The catalog and bundle stage neither external implementations nor packages from the network. [Offline builder](../tools/catalog/build.py) · [Worker image](../tests/bridge/Dockerfile.api-fixture)

The approved local profile uses YAML front matter with a stable `name` matching the directory, a `description`, and `compatibility`. The catalog validates this restricted profile. The native integration test exercises the real Norma loader rather than relying solely on validation of the front matter. The native worker uses fixed argv and the dedicated service adapter. Discovery supplies model guidance and grants no MCP privileges. [Norma source trace](../compatibility/ARTEX-SPECIFICATION.md) · [Native adapter](../integrations/artex/README.md)

## Architecture and overlap

| Domain | Selected boundary |
| --- | --- |
| Reconnaissance | Reviewed OpenAPI and saved HAR metadata produce operation inventory. Live discovery remains a Core responsibility. |
| API security | Authenticated saved observations feed the local authorization auditor and matrix. One comparator serves both modes. |
| Web application security | Browser Controls assesses saved HTTP headers. Browser navigation and capture remain outside the bundle. |
| Security testing | Deterministic API plans and regression comparison use the same operation and scenario identities. Plans never earn execution credit. |
| Source code security | Reviewed upstream static tools remain pinned references pending license and sandbox review. |
| Evidence and reporting | Shared inventory, SARIF normalization, findings validation, coverage and existing report extraction. |
| Orchestration | The workflow tester reads saved state transitions. The native adapter owns staged execution, receipt validation and recovery of known interrupted tasks. |

The migration keeps the existing implementations and directs comparable use cases to a single local entry point. Generic SARIF ingestion and Semgrep-specific merging have different equivalence rules. Both stay inventoried, with generic ingestion preferred for normalization. Coverage validation uses the Analyzer implementation and retains separate output semantics. The earlier exact duplicate reporting prompts remain excluded from adoption. No additional Skills or upstream code were copied in this work. [Prior duplicate decisions](../inventory/duplicates.json) · [Adoption index](../adopted/README.md)

## Core compatibility and evidence handoff

| Interface | Pinned reference behavior | Existing Core status and adoption gate |
| --- | --- | --- |
| Skill invocation | Norma loads local manifests and supplies instructions. The companion process is a separate runner invocation. | Confirm discovery and trusted command registration on the deployed version. |
| Input and dependencies | The offline CLI accepts bounded JSON on stdin. The native runner supports argv and staged files. Worker requires Python and libseccomp. | Confirm owned staging, process limits, fixed argv and worker dependencies in the actual deployment. |
| Output and errors | Structured stdout, explicit CLI exit codes, runner timeout/truncation flags, and bounded payload. Exit zero alone does not assert security success. | Consume structured runner results. Confirm the deployment does not flatten status or truncate evidence silently. |
| Authorization | The adapter accepts a trusted principal, checks assessment ownership and verifies producer scope. The pinned panel uses a shared operator subject and has no task owner field. | Establish a verified per-principal identity and durable assessment ownership before exposing panel routes. |
| Cancellation and cleanup | Native fixture tests cover timeout and explicit recovery of an interrupted sealed receipt. | Confirm runtime cancellation and reconcile staged tasks at startup before permitting operational use. |
| Result persistence | Private sealed receipts store digests and evidence pointers. Analyzer scenario bindings were verified. Other modes have invocation receipts. | Register an owner-checked Core ingestion path and verify assessment lifecycle. |

The deployed Core on the VPS was outside the inspection scope. Tests used BaaRai/ARTEX at `0c818cad9d1814454114454a7bafb90535301d85` and its pinned Norma replacement, so they establish compatibility only for that fixture boundary. [Runner source trace](../compatibility/RUNTIME-CONTRACT.md) · [Runtime reproduction](../integrations/artex/README.md)

Preserve Core as the authority for raw traffic, findings, coverage, audit history and execution authorization. At handoff, preserve the producer repository, source commit, version, execution ID, input/output digests, artifact reference and zero-based record index, timestamp, and verification state. The Core should resolve references within the authorized assessment and reject mismatched receipts. Keep application assertions separate from worker execution success. [Projection schema](../evidence/SCHEMA.md) · [API evidence schema](../evidence/API-TESTING.md)

| Input | Existing route or integration requirement |
| --- | --- |
| HAR and OpenAPI | Reviewed offline adapters emit operation and schema observations. Raw traffic stays with its owner. |
| Authorization and browser | Redacted observations preserve the assertion or control status. Missing evidence remains unknown. |
| SARIF | Normalize tool and rule provenance, retain original references, and avoid merging occurrences on text similarity. |
| Coverage | Source rows require execution evidence. Deduplicate by artifact digest and record index. |
| ZAP alerts | Accept only saved, redacted, assessment-owned alert observations mapped by a reviewed producer. Keep alerts unverified unless independently confirmed. |
| Receipts | Verify the seal and ownership in the existing adapter before correlating output or granting execution credit. |

## ZAP and MCP

The reported deployment is ZAP 2.17.1 with MCP add-on 0.5.0. Reviewed ARTEX-Pro source references 0.4.0, so its build and lifecycle evidence does not establish compatibility with the reported combination. The five proposed deployment tools are `zap_version`, `zap_info`, `zap_get_passive_scan_status`, `zap_list_resources`, and `zap_read_resource`. Live reachability and effective privileges remain unverified. [Prior ZAP source review](ZAP-INTEGRATION.md) · [Prior transport review](MCP-INTEGRATION.md)

At the Core boundary, the first three tools are status metadata. Resource enumeration must be filtered to the authorized assessment. Resource reads must use server-issued, assessment-owned identifiers and bounded outputs. Normalize any exported alert data offline. Host authorization must explicitly map individual tools and resource scopes. The local package has no MCP declarations and contains no live connector or active scanning command.

## Security, licensing and adoption

The existing audits record filesystem-scope findings, licensing decisions and selected dependency hashes. The tree inventory shows where licenses and dependency files exist. A path or GitHub license label alone does not establish redistribution permission. The reviewed Markdown fence extraction retains its AGPL source and notices. Original local source still has no repository-wide license grant. The staged bundle is intended for local validation under the repository owner's authority. [License decisions](../audits/licensing/component-decisions.json) · [License assessment](LICENSE-ASSESSMENT.md) · [Security findings](../audits/security/findings.json) · [Checksums](../evidence/SHA256SUMS)

Adopt in order. Stage and verify the first-party package. Confirm discovery and fixed-command execution using the existing Core contract. Establish per-assessment ownership, producer registration, artifact validation, and durable result ingestion. Run complete and intentionally incomplete synthetic fixtures through the authenticated deployment boundary. Evaluate ZAP status and resource tools separately after verifying connector scope. Review each external candidate's scripts, filesystem and subprocess use, network and credential handling, unsafe deserialization and command construction, dependency integrity, and license obligations before adoption.

## Verification

The local Python suite passed 43 tests with zero skips, including the pinned Haralyzer container fixture. The catalog checks cover inventory completeness, duplicate identity prevention, command parity between the Go and Python dispatchers, restricted metadata, and staging with a smoke execution from the resulting bundle. The pinned Go suite passed all six selected top-level tests, including actual Norma discovery, all five native Docker modes, producer trust and controlled interruption recovery.

```bash
python3 tools/catalog/build.py --check
ARTEX_HAR_SOURCE=/tmp/artex-har-src ARTEX_HAR_DEPS=/tmp/artex-har-deps \
  python3 -m unittest discover -s tests -v

# From the pinned ARTEX sandbox checkout with the bridge tests copied in.
ARTEX_CATALOG_BUNDLE="$bundle/bundle" ARTEX_API_FIXTURE_IMAGE=artex-api-fixture:phase3 GOPROXY=off \
  go test -buildvcs=false -count=1 -v ./sandbox \
  -run '^Test(APICatalogSkillDiscovery|NativeAPI(TestingEvidence|EvidenceAcceptance)|APIEvidence(ReceiptInterruption|ProducerTrust|RecoverOwnedInterruptedRun))$'
```
