# Skill selection

Six components form the first pack. Prefer the already exercised implementations for immediate local work. New Phase 7 candidates were inspected statically and upstream code was not executed in this phase.

| Capability | Preferred implementation | Evidence and cost |
|---|---|---|
| Saved HTTP inventory | Haralyzer | Pinned Python libraries. Already ran through the real Docker runner on synthetic HAR. Use the existing allowlisted projection and bounded staged input. |
| Authorization comparison | authorization-matrix | Standard-library Python. Fixture validated with malformed, oversized and conflicting observations. Requires the reviewed stdin bridge for runner use. |
| Browser response controls | browser-controls | Standard-library Python. Source bounds and test cases cover CSP, framing and MIME sniffing from supplied responses. Validate synthetic handoff before use. |
| Finding normalization | Trail of Bits SARIF helpers | Standard-library Python. Fixture validated. Use namespaced identity and bounded parsing. Existing Semgrep-specific merge solves a narrower collision problem. |
| Findings contract | Cloudflare findings validator | Uses Node built-ins and a pinned report schema. Bounded regular-file input and capped diagnostics. Stage a trusted directory and inspect redacted diagnostics before registration. |
| Coverage contract | Cloudflare coverage validator | Uses Node built-ins. Bounded parser and documented synthetic tests. Distinct from validating findings or calculating API document coverage. |

All six process evidence without an LLM. They reduce repeated capture parsing, authorization comparison, finding normalization and report-shape checking. No token or performance measurement was taken.

CodeQL's saved database quality utility checks extraction completeness. It is deferred behind artifact confinement and a CodeQL database producer. The dependency auditor's embedded advisory set and simplified version comparisons are insufficient for authoritative triage. The scanner and SBOM checker remain rejected as shipped because SEC-001, SEC-002 and SEC-003 remain open. Postman, Redocly and oasdiff are deferred until their pinned toolchains and offline input boundaries are validated. The regression reporting prompt is retained as editorial reference.

The root notices were inspected and linked. Cloudflare shows MIT, the Trail of Bits collection shows CC-BY-SA-4.0, and the community checkers have the AGPL notice. This assessment supplies no blanket clearance for bundled files or dependencies. The adoption pack uses references and original instructions. [Skill catalog](../inventory/skills.csv)
