# 0x4m4/hexstrike-ai

Canonical repository [0x4m4/hexstrike-ai](https://github.com/0x4m4/hexstrike-ai). Inspected `d689933ff579d839c676c82b231f8e98326c5f04` on `master`. Commit timestamp 2026-08-03T14:33:01Z; archived False; latest release observation unverified . Root license metadata `MIT`. Scope 14 tree paths and 6 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

The repository separates an MCP-facing bridge from a server that can invoke local tools. The bridge config is an integration descriptor; no standalone offline passive engine or durable evidence validator was established in the inspected tree. [hexstrike_server.py](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/hexstrike_server.py) · [hexstrike_mcp.py](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/hexstrike_mcp.py) · [hexstrike-ai-mcp.json](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/hexstrike-ai-mcp.json) · [requirements.txt](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/requirements.txt)

## Dependencies, policy, and tests

[LICENSE](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/LICENSE) · [README.md](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/README.md) · [requirements.txt](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/requirements.txt)

No separate relevant tests located within the inspected selection; see the source references above. Tests were read as evidence only.

## Boundaries and disposition

Security-blocked for reuse as an execution surface. Existing ARTEX runner and MCP controls supersede this boundary. Provider accounting, separate memory, tests and robust cancellation were not established.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified. Across the requested architecture dimensions, capabilities beyond the positive source observations are unverified. In particular, no complete provider, budget accounting, cancellation, isolation, and approval path was exercised. Missing implementation evidence is not evidence of absence.

The pinned requirements use dependency ranges, including Flask and Requests; the manifest alone does not establish a reproducible or audited closure. [Requirements](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/requirements.txt)
