# Runtime contract

[The pinned skill specification](ARTEX-SPECIFICATION.md) records discovery and metadata activation. Phase 3 traced the Docker backend and its client from the same source revision.

The task client validates the task ID and posts an execution request to the task runner. The runner requires its bearer credential and validates executable arguments, environment and the workdir. Missing task context is handled as an error in required mode. [Client](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/client.go#L108-L115) · [Runner](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/runner.go#L59-L122) · [Agent](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/agent/sandbox.go#L90-L120)

Docker maps the task-specific host directory into /workspace. The exec request passes argv, environment and workdir, runs as the configured worker UID and GID, and attaches stdout and stderr. The exec request does not attach stdin. This supports a staged-file handoff in principle. The source reviewed here does not establish a permission-checked path for uploading an operator artifact to that mount. [Task directory](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/docker.go#L419-L430) · [Worker bind](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/docker.go#L578-L612) · [Exec request](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/docker.go#L644-L716)

Docker demultiplexes bounded output and reports exit status, truncation and timeout. The agent formats stdout and stderr together and maps timeout and nonzero exit into tool errors. A JSON adapter should consume structured runner output or a controlled artifact, with explicit checks for exit status, timeout and truncation. [Docker capture](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/sandbox/docker.go#L715-L757) · [Tool result](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/agent/sandbox.go#L165-L194)

The local [projection](../tools/evidence/project.py) validates a confined staged basename and emits structured JSON. Its fixture tests exercised the handoff contract in a local temporary directory. ARTEX backend mounting, staging authorization, captured output, and effective permissions remain unverified at runtime.

## Phase 5 actual Docker backend

The pinned DockerBackend ran two synthetic HAR tasks through the actual runner HTTP handler. Verified behavior includes per-task worker mounts, the execution wrapper, structured synchronous output, timeout and truncation, and deleting one task while its sibling remained usable. Staging was operator-controlled. Panel task ownership, artifact/API isolation, execution-bound result persistence and explicit cancellation remain open. [Phase 5 evidence](../reports/PHASE5-NATIVE-INTEGRATION.md)

## Phase 6 panel principal boundary

The native panel authenticated a shared operator and returned task metadata after opening a fresh PostgreSQL connection. It rejected both independent database user records during HTTP login. The Docker backend regression passed separately. This establishes neither owner-only authorization nor a durable execution/result binding. [Panel integration results](../reports/PHASE6-NATIVE-PANEL-INTEGRATION.md)
