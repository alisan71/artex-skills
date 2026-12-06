# Evidence and artifacts

| Artifact | Existing ARTEX / Skills | Selected comparison and adoption line |
| --- | --- | --- |
| HAR and HTTP | Native HAR plus reviewed offline projection | MITM-HAR is duplicate; MITM-COOKIES is narrower. Preserve ordered duplicate headers and restrict normalization to reviewed fields. |
| OpenAPI and Postman | Existing operation and schema observations, with a previously inventoried Postman library | Keep unresolved or remote references offline and explicitly incomplete. No new Postman parser was identified among the 15. |
| SARIF | Existing Trail of Bits helper adoption record and local reviewed SARIF path | SEM-SARIF is an optional adapter for an existing approved tool. STRIX-SARIF may inform export; one canonical ingestion/normalization owner. |
| Findings and severity | ARTEX stores findings and verification status | RED-REDACT informs evidence scrubbing and SHAN-SCHEMA separates confidence, findings, limitations and coverage. Structural validation is not corroboration. |
| Hashes and provenance | Native adapter signs the producer envelope and seals invocation receipts | Independently resolve digest, owner, target, rule version and record pointer under an authoritative artifact store before treating a verdict as proof. |
| Coverage and regression | Existing engine separates discovery and execution; requirements/baseline are inputs | STRIX-COV informs explainability. Freeze server-owned denominators and historical revisions; resolve runs separately from discovered operations. |
| Reporting and follow-up | ARTEX reporting and finding work already exist | Stable rendered views and explicit limitation metadata are more useful than another persistence service. Remediation tracking should reference original and verified retest evidence. |

For later acceptance, bind evidence to an assessment-owned immutable digest, execution and record ID, engine and rules revision, observer, expectation, result and timestamp. Treat deduplication, validity, reproducibility and confirmation as distinct states. Reject an artifact that crosses assessments, disagrees with its digest, repeats an earlier record, or lacks a required assertion.

[Existing evidence schema](https://github.com/alisan71/artex-skills/blob/92073eeb0b29b931eeb0684230d1a7ced86e415f/evidence/API-TESTING.md) · [Native finding workflow](https://github.com/BaaRai/ARTEX/blob/3cb06383fd99ffe7686abe1d375de11da7cfad54/agent/finding_workflow.go) · [Pinned component and test sources](components.json)
