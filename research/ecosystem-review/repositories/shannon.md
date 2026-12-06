# KeygraphHQ/shannon

Canonical repository [KeygraphHQ/shannon](https://github.com/KeygraphHQ/shannon). Inspected `ccd96a286f635c6d1d7ccab1e353f7146ed81fc0` on `main`. Commit timestamp 2026-12-02T08:47:22Z; archived False; latest release observation v3.7.0 2026-12-02T09:11:26Z. Root license metadata `AGPL-3.0`. Scope 410 tree paths and 22 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

The Temporal workflow and worker files separate coordination from provider sessions. Capella constructs stage-specific context, and SARIF parsing is a separate reconciliation input. Checkpoint and report schemas make rendering independent of raw tool output. [apps/worker/src/temporal/workflows.ts](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/apps/worker/src/temporal/workflows.ts) · [apps/worker/src/session-manager.ts](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/apps/worker/src/session-manager.ts) · [apps/worker/src/ai/sast/capella/prompt-context.ts](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/apps/worker/src/ai/sast/capella/prompt-context.ts) · [apps/worker/src/services/report-output-schema.ts](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/apps/worker/src/services/report-output-schema.ts)

## Dependencies, policy, and tests

[LICENSE](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/LICENSE) · [README.md](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/README.md) · [docker-compose.yml](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/docker-compose.yml) · [package.json](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/package.json) · [docs/configuration.md](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/docs/configuration.md) · [apps/worker/configs/config-schema.json](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/apps/worker/configs/config-schema.json)

No separate relevant tests located within the inspected selection; see the source references above. Tests were read as evidence only.

## Boundaries and disposition

Retain report-schema and checkpoint patterns as reference. Capella's review/critic stages are model-mediated and are not equivalent to deterministic dataflow or independent human adjudication. Verify AGPL terms and platform dependencies before any reuse.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified. Across the requested architecture dimensions, capabilities beyond the positive source observations are unverified. In particular, no complete provider, budget accounting, cancellation, isolation, and approval path was exercised. Missing implementation evidence is not evidence of absence.

The selected Temporal activities explicitly distinguish try-cancel from waiting for cancellation completion. Waiting for a report/checkpoint writer is a useful transaction-boundary pattern. This only establishes declared workflow behavior, not a guarantee that every external worker or provider stops promptly. [Cancellation policies](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/apps/worker/src/temporal/workflows.ts#L136-L224)
