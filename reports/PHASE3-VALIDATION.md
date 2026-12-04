# Phase 3 fixture validation

Three exact upstream components were exercised in isolated Python subprocesses. Their source blobs were checked against the existing manifest. Haralyzer used two version-pinned local wheels with recorded hashes and no source builds. The probes blocked network and further process creation with seccomp and imposed memory and CPU limits.

| Component | Observed result |
|---|---|
| Haralyzer | Extracted method, raw URL and status consistently. Rejected malformed JSON, preserved duplicated entries, accepted a document larger than the projection limit and retained the dummy token in its raw URL. |
| Authorization checker | Produced the expected policy comparison. Identical observations produced the same result and conflicting observations returned unknown. Rejected malformed, oversized, duplicate-key and unexpected secret-field inputs with a structured error. |
| Trail of Bits SARIF helpers | Extracted and summarized findings consistently, and deduplicated repeated findings. Rejected malformed JSON syntax. Wrong document shape raised an unstructured exception. The loader accepted a larger artifact and the normalized finding retained the dummy message. |
| Postman SDK, Redocly and oasdiff | Fixtures were prepared. Pinned dependency closure and the applicable toolchain checks remain open, so these components were not executed. |

Eight local regression tests passed. Coverage includes staged file handoff, link and FIFO rejection, input limits, malformed input, credential-field omission, scope boundaries, deterministic merging and preservation of different observations. The evidence projection accepts reviewed field records. Producer-specific extraction and alias mapping remain separate steps.

The three upstream results are evaluated standalone. The local file handoff does not run a Docker worker, Kubernetes pod or the full ARTEX system. [Machine-readable results](../evidence/PHASE3-FIXTURE-RESULTS.json) · [Evidence schema](../evidence/SCHEMA.md)
