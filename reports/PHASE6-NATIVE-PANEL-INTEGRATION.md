# Phase 6 native panel integration

**PARTIAL.** The pinned panel cannot authenticate two independent principals in its current configuration and implementation. The actual HTTP authentication handler rejected both independently configured database users. It accepted the shared operator account. The separate Docker runner regression does not establish a panel-to-worker evidence flow.

| Pin | Selection |
|---|---|
| Baseline | `829f1bc8d60fdca4742dc6c61972bd966741f7b1` |
| Panel and backend | BaaRai/ARTEX `0c818cad9d1814454114454a7bafb90535301d85` |
| Norma | v0.4.13, `ab72477cc131c52c93dc843f4513c8e280a821c8` |
| PostgreSQL | 16.16, `postgres:16-alpine@sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d` |
| Docker fixture base | `python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`, as in Phase 5 |

## Architecture and boundary

The production API handler composes the authentication and route-permission middleware. Login reads the PostgreSQL settings store and issues a JWT for the shared operator role. The session gate verifies token state and the password epoch. Migration 0029 defines separate user, identity and session storage, and its header explicitly describes the storage-only status. [HTTP handler](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/server.go#L1150-L1165) · [Login and JWT subject](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/auth.go#L650-L709) · [Migration 0029](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/db/migrations/0029_users.sql#L1-L15)

Database startup applies the base schema and numbered migrations. The task creation transaction persists an exploration and task together. The task metadata observed here has a task ID and lifecycle status. Phase 6 located no execution-to-HAR-result relation in the reviewed path that binds a principal, task, execution, artifact, and independent result digest. [Database initialization](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/db/db.go#L177-L225) · [Task model](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/db/schema.sql#L525-L558) · [Transaction](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/db/tasks.go#L202-L242)

The panel task creation path persists metadata and then enters the task launch flow. The Phase 6 fixture creates inert metadata through the native manager, and retrieves it through the real HTTP handler using the shared operator JWT. This avoids launching the model-backed planner without a verified principal boundary. A fresh manager and PostgreSQL connection recovered the task metadata. This is connection and application-state recovery, while server-process restart and durable evidence-result retrieval remain unverified. [Task handler](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/server.go#L1960-L2005) · [Phase 5 Docker lifecycle](PHASE5-NATIVE-INTEGRATION.md)

## Runtime outcomes

The native handler rejected two independent user/password pairs at login with HTTP 401. Shared operator login returned HTTP 200. Unauthenticated task metadata retrieval returned 401, and authenticated retrieval returned 200 before and after reopening the database connection. The test did not simulate cross-principal access with two shared-operator tokens.

Owner-only staging, execution, retrieval and deletion, forged task or execution IDs, concurrent staging and retrieval, cancellation, rollback of evidence-result persistence and replay remain open. The two-worker mount checks exercise runner filesystem separation only. All three upstream security findings remain open. The single-operator login is a verified capability gap for this requirement, with no assertion of a new vulnerability.

## Reproduction and cleanup

Copy the [panel test](../tests/bridge/panel_postgres_test.go) into the pinned ARTEX checkout's server package. Use a fresh PostgreSQL container pinned as above, bound to loopback only, and provide its synthetically generated credentials through `ARTEX_PG_DSN`. Set `ARTEX_PHASE6_DISPOSABLE=1` and run `GOPROXY=off go test -buildvcs=false -count=1 -v ./server -run '^TestPanelPostgresEvidenceBoundary$'`. The actual production API handler is exercised in-process. No interactive web UI is served.

For the isolated Docker and Python regressions, use the commands and prerequisites from [Phase 4](PHASE4-INTEGRATION.md) and [Phase 5](PHASE5-NATIVE-INTEGRATION.md). [Machine-readable outcomes](../evidence/PHASE6-RESULTS.json) record the gate decisions. No production service or data was accessed.
