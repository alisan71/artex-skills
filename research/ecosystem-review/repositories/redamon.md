# samugit83/redamon

Canonical repository [samugit83/redamon](https://github.com/samugit83/redamon). Inspected `bfa40dbe68e4504d3ea22113e8b258c237bd494b` on `master`. Commit timestamp 2026-12-03T10:13:26Z; archived False; latest release observation v8.0.0 2026-11-28T20:32:44Z. Root license metadata `MIT`. Scope 8887 tree paths and 21 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

Budget tracking accounts for owner and actor, supports cached budget reads, and batches usage. Its default fetch and reporting functions depend on a service. The code-intelligence ledger, redaction helpers and request broker are separately identifiable modules. [agentic/llm_budget.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/llm_budget.py) · [agentic/code_intel/ledger.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/code_intel/ledger.py) · [agentic/orchestrator_helpers/finding_redaction.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/orchestrator_helpers/finding_redaction.py) · [agentic/agent_in_the_loop/broker.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/agent_in_the_loop/broker.py)

## Dependencies, policy, and tests

[LICENSE](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/LICENSE) · [README.md](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/README.md) · [SECURITY.md](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/SECURITY.md) · [THIRD-PARTY-LICENSES.md](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/THIRD-PARTY-LICENSES.md) · [docker-compose.yml](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/docker-compose.yml) · [requirements-test.txt](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/requirements-test.txt) · [agentic/requirements.txt](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/requirements.txt)

[requirements-test.txt](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/requirements-test.txt) · [agentic/tests/test_finding_guard.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/tests/test_finding_guard.py) · [agentic/tests/test_finding_redaction.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/tests/test_finding_redaction.py) · [agentic/tests/test_llm_budget.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/tests/test_llm_budget.py) · [scanners/capture_proxy/tests/test_session_extract.py](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/scanners/capture_proxy/tests/test_session_extract.py) Tests were read as evidence only.

## Boundaries and disposition

Offline redaction design and budget instrumentation are candidates; do not adopt service callbacks, graph dependencies or automation. Redaction is heuristic, so test with synthetic secret canaries and treat redacted content as sensitive.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified. Across the requested architecture dimensions, capabilities beyond the positive source observations are unverified. In particular, no complete provider, budget accounting, cancellation, isolation, and approval path was exercised. Missing implementation evidence is not evidence of absence.
