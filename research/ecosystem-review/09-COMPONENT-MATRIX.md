# Component matrix

The 100-point rubric covers gap fit, independent reuse, token potential, quality, security, resources and license in that order, with weights 25/20/15/15/10/10/5. The numbers are source-review judgments, not performance measurements. A legal or boundary blocker overrides scores. [Component data and per-criterion reasons](components.json)

| ID | Component | Disposition | Score | Evidence |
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
| OSM-POOL | Pool and clear transient template maps | ARCHITECTURAL_PATTERN_ONLY | 74 | [pin](https://github.com/j3ssie/osmedeus/blob/6c9f6fd79a40b1ae6524cceb7061f60133f07219/internal/template/context_pool.go) |
| SEM-SARIF | Normalize local static-analysis findings through SARIF | REUSE_AS_OFFLINE_ADAPTER | 74 | [pin](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/src/semgrep/formatter/sarif.py) |
| MITM-HAR | HAR-to-flow parsing | ALREADY_COVERED | — | [pin](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/mitmproxy/io/har.py) |
| TOB-SARIF | SARIF rule and occurrence helpers | ALREADY_COVERED | — | [pin](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/static-analysis/skills/sarif-parsing/resources/sarif_helpers.py) |
| SEM-TAINT | Static rule-based dataflow engine | EXCESSIVE_DEPENDENCIES | — | [pin](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/src/tainting/OSS_dataflow_tainting.ml) |
| VULN-SYMBOL | Jedi symbol resolution and definition retrieval | REUSE_AS_REFERENCE | — | [pin](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/vulnhuntr/symbol_finder.py) |
| CAI-COMPACT | Recent findings and compact handoff state | LICENSE_BLOCKED | — | [pin](https://github.com/aliasrobotics/cai/blob/6dc79257777f5f1c9500b4d2319935d34a47412e/src/cai/util/session_compact.py) |
| HEX-BRIDGE | MCP to server command-tool integration | SECURITY_BLOCKED | — | [pin](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/hexstrike_mcp.py) |
| HACKSYNTH | Requested source unavailable | UNVERIFIED | — | Unavailable |
