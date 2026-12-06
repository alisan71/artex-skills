# j3ssie/osmedeus

Canonical repository [j3ssie/osmedeus](https://github.com/j3ssie/osmedeus). Inspected `6c9f6fd79a40b1ae6524cceb7061f60133f07219` on `main`. Commit timestamp 2026-11-25T12:19:29Z; archived False; latest release observation v5.1.4 2026-11-21T08:53:02Z. Root license metadata `MIT`. Scope 1205 tree paths and 18 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

The Go platform separates reusable template contexts, stored agent sessions, and SARIF-oriented workflow helpers. Its context pool explicitly clears reused maps before returning them. [internal/template/context_pool.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/template/context_pool.go) · [internal/functions/sarif_functions.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/functions/sarif_functions.go) · [internal/database/agent_session.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/database/agent_session.go) · [internal/template/context_pool_test.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/template/context_pool_test.go)

## Dependencies, policy, and tests

[LICENSE](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/LICENSE) · [README.md](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/README.md) · [SECURITY.md](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/SECURITY.md) · [go.mod](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/go.mod) · [internal/config/config.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/config/config.go) · [internal/config/config_test.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/config/config_test.go)

[internal/config/config_test.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/config/config_test.go) · [internal/core/report_test.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/core/report_test.go) · [internal/functions/sarif_functions_test.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/functions/sarif_functions_test.go) · [internal/template/sharded_engine_test.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/template/sharded_engine_test.go) · [pkg/cli/skills_test.go](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/pkg/cli/skills_test.go) Tests were read as evidence only.

## Boundaries and disposition

Potentially reuse only the pool hygiene pattern after allocation profiling. Existing ARTEX ingestion and orchestration already cover the broad platform. Template state is not policy or approval state.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified. Across the requested architecture dimensions, capabilities beyond the positive source observations are unverified. In particular, no complete provider, budget accounting, cancellation, isolation, and approval path was exercised. Missing implementation evidence is not evidence of absence.
