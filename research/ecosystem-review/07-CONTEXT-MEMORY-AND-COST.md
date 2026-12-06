# Context, memory and cost

ARTEX already has task/intent budgeting and context telemetry. Preserve their accounting and add selective context projections, not a replacement ledger. Reserve the output budget separately. Estimator errors and unknown model ceilings must be observable. [ARTEX budget source](https://github.com/BaaRai/ARTEX/blob/3cb06383fd99ffe7686abe1d375de11da7cfad54/agent/budget.go) · [Telemetry](https://github.com/BaaRai/ARTEX/blob/3cb06383fd99ffe7686abe1d375de11da7cfad54/llmrec/context_telemetry.go)

| Pattern | Evidence and decision |
| --- | --- |
| Context and output ceilings | Strix resolves model metadata and estimates tokens with fallbacks. Reconcile estimates against ARTEX telemetry without calling a new model. |
| Recent sections first | PentAGI retains recent typed sections and passes selected history through a summarizer callback. Use deterministic truncation first and keep mandatory evidence handles. |
| Summary cache | PentestAgent caches summaries separately from persisted conversations. Scope cache keys to assessment, redaction revision and policy; cached summaries are untrusted derived data. |
| Structured history | PentestGPT records revisions, observations and leases. Keep stable artifact handles and an incremental (revision, rule pack, input digest) index instead of repeatedly including raw outputs. This is a proposed ARTEX pattern, not an upstream performance result. |
| Compact handoff | CAI snapshots and bounded summary text provide a conceptual comparison. The inspected license blocks code adoption. |
| Budget service | RedAmon budget code has owner/actor checks and batched usage but default service callbacks. Keep its instrumentation concepts inside existing ARTEX telemetry. |
| Reduced allocation | Osmedeus clears pooled maps; only evaluate if profiling shows material allocation pressure. Test with concurrency and private evidence keys. |

Define maximum artifact bytes, fan-out, queue depth and cancellation behavior before any online integration. For incremental evaluation, compare identical fixture inputs using the existing and proposed views. Measure peak RSS, bytes stored, wall time, provider token usage (if separately authorized later), cache correctness and evidence completeness. This review found code and related tests; it did not reproduce upstream benchmarks or measure token savings.

[Strix context limits](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/llm/context_budget.py) · [PentAGI chain summary](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/csum/chain_summary.go) · [PentestAgent memory](https://github.com/GH05TCREW/PentestAgent/blob/5bcf872186c12583cb4295b3f6e7cda80e92b59a/pentestagent/llm/memory.py) · [Additional component evidence](components.json)
