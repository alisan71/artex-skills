# Executive summary

Source reviewed for 14 of 15 required projects. HackSynth is inaccessible. The inventory identifies 24 components. Tag counts include 11 defensive reuse candidates, 1 compatible Skill candidate, 9 deterministic offline candidates, and 4 context or memory candidates. 6 component entries are excluded from adoption, including duplicates, blockers and unavailable source. A candidate classification is not license clearance.

The most useful sequence is local defensive review guidance, saved-artifact passive checks, independent evidence and coverage validation, then bounded context and memory optimization. The operator's resource budget favors small existing processes and no additional platform. No benchmarks, external model calls or live production verification were performed.

| ID | Candidate | Disposition | Score | Evidence |
| --- | --- | --- | ---: | --- |
| ZAP-COOKIE | Cookie attribute policy including SameSite checks | REUSE_AS_REFERENCE | 89 | [pin](https://github.com/zaproxy/zap-extensions/blob/8de6f34c09a8af8e3111de6b0400362d79391e88/addOns/pscanrules/src/main/java/org/zaproxy/zap/extension/pscanrules/CookieSameSiteScanRule.java) |
| MITM-COOKIES | Deterministic HTTP cookie syntax handling | REUSE_AS_LIBRARY | 88 | [pin](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/mitmproxy/net/http/cookies.py) |
| ZAP-CACHE | Cache directive inspection with applicability conditions | REUSE_AS_REFERENCE | 88 | [pin](https://github.com/zaproxy/zap-extensions/blob/8de6f34c09a8af8e3111de6b0400362d79391e88/addOns/pscanrules/src/main/java/org/zaproxy/zap/extension/pscanrules/CacheControlScanRule.java) |
| RED-REDACT | Known-value masking and heuristic finding text redaction | REUSE_AS_REFERENCE | 87 | [pin](https://github.com/samugit83/redamon/blob/bfa40dbe68e4504d3ea22113e8b258c237bd494b/agentic/orchestrator_helpers/finding_redaction.py) |
| ZAP-CONTENT | Response content-type presence rule | REUSE_AS_REFERENCE | 86 | [pin](https://github.com/zaproxy/zap-extensions/blob/8de6f34c09a8af8e3111de6b0400362d79391e88/addOns/pscanrules/src/main/java/org/zaproxy/zap/extension/pscanrules/ContentTypeMissingScanRule.java) |
| STRIX-BUDGET | Context-window lookup and token-estimate fallback | ARCHITECTURAL_PATTERN_ONLY | 84 | [pin](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/llm/context_budget.py) |
| PENTAGI-CONTEXT | Recent-section retention and configurable compression | ARCHITECTURAL_PATTERN_ONLY | 83 | [pin](https://github.com/vxcontrol/pentagi/blob/bfe9bf15a5748c71d265cad6c1ef8eab293ce98b/backend/pkg/csum/chain_summary.go) |
| PGPT-LEASE | Revisioned run-state and task lease persistence | ARCHITECTURAL_PATTERN_ONLY | 83 | [pin](https://github.com/GreyDGL/PentestGPT/blob/e8b1bb77d1ac00329675cec3b060aba971ec1ac8/pentestgpt_agent/src/pentestgpt_agent/memory.py) |
| STRIX-SARIF | SARIF rendering of findings and coverage metadata | REUSE_AS_OFFLINE_ADAPTER | 82 | [pin](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/report/sarif.py) |
| PA-CACHE | Token-aware conversation summary caching | ARCHITECTURAL_PATTERN_ONLY | 79 | [pin](https://github.com/GH05TCREW/pentestagent/blob/5bcf872186c12583cb4295b3f6e7cda80e92b59a/pentestagent/llm/memory.py) |
| STRIX-COV | Explain coverage gaps from graph and run evidence | REUSE_AS_REFERENCE | 79 | [pin](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/report/coverage.py) |
| TOB-CONTEXT | Structured passive code-review context guidance | REUSE_AS_SKILL | 78 | [pin](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/audit-context-building/skills/audit-context-building/SKILL.md) |
| ZAP-ENGINE | Rule registry and lifecycle policy model | ARCHITECTURAL_PATTERN_ONLY | 78 | [pin](https://github.com/zaproxy/zaproxy/blob/c59b316f021dc68a9e733a0903721b7c05864ed8/zap/src/main/java/org/zaproxy/zap/extension/pscan/PassiveScanRuleManager.java) |
| ZAP-DEBUG | Recognize diagnostic text under passive evidence policy | REUSE_AS_REFERENCE | 77 | [pin](https://github.com/zaproxy/zap-extensions/blob/8de6f34c09a8af8e3111de6b0400362d79391e88/addOns/pscanrules/src/main/java/org/zaproxy/zap/extension/pscanrules/InformationDisclosureDebugErrorsScanRule.java) |
| SHAN-SCHEMA | Typed reporting model distinguishing findings, coverage and limitations | ARCHITECTURAL_PATTERN_ONLY | 75 | [pin](https://github.com/KeygraphHQ/shannon/blob/ccd96a286f635c6d1d7ccab1e353f7146ed81fc0/apps/worker/src/services/report-output-schema.ts) |

[Roadmap](13-PRIORITY-ROADMAP.md) · [All scores](09-COMPONENT-MATRIX.md) · [Reference baseline](01-ARTEX-BASELINE.md)
