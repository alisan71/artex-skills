# vxcontrol/pentagi

Canonical repository [vxcontrol/pentagi](https://github.com/vxcontrol/pentagi). Inspected `bfe9bf15a5748c71d265cad6c1ef8eab293ce98b` on `main`. Commit timestamp 2026-12-05T15:16:54Z; archived False; latest release observation v2.2.0 2026-10-05T06:59:50Z. Root license metadata `MIT`. Scope 1785 tree paths and 27 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

The Go backend distinguishes graph context, tool-visible memory and chain summarization. The summarizer accepts a handler and applies recent-section and byte limits; summaries are derived views. Deployment manifests include optional observability and graph services. [backend/pkg/graph/context.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/graph/context.go) · [backend/pkg/tools/memory.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/tools/memory.go) · [backend/pkg/csum/chain_summary.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/csum/chain_summary.go) · [backend/pkg/csum/chain_summary_test.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/csum/chain_summary_test.go)

## Dependencies, policy, and tests

[LICENSE](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/LICENSE) · [README.md](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/README.md) · [docker-compose.yml](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/docker-compose.yml) · [docker-compose-langfuse.yml](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/docker-compose-langfuse.yml) · [backend/go.mod](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/go.mod) · [backend/docs/config.md](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/docs/config.md)

[backend/cmd/installer/wizard/models/helpers/calc_context_test.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/cmd/installer/wizard/models/helpers/calc_context_test.go) · [backend/pkg/graph/context_test.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/graph/context_test.go) · [backend/pkg/server/auth/session_generation_test.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/server/auth/session_generation_test.go) · [backend/pkg/server/auth/session_test.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/server/auth/session_test.go) · [backend/pkg/tools/memory_test.go](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/tools/memory_test.go) Tests were read as evidence only.

## Boundaries and disposition

Reuse the retention policy as a design idea with local artifact references. A second graph or observability stack does not fit the VPS. Exact deployment egress, approval coverage and cross-tenant controls are unverified.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified. Across the requested architecture dimensions, capabilities beyond the positive source observations are unverified. In particular, no complete provider, budget accounting, cancellation, isolation, and approval path was exercised. Missing implementation evidence is not evidence of absence.
