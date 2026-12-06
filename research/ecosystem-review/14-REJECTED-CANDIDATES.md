# Excluded and unverified candidates

| ID | Item | Decision | Score | Evidence |
| --- | --- | --- | ---: | --- |
| MITM-HAR | HAR-to-flow parsing | ALREADY_COVERED | — | [pin](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/mitmproxy/io/har.py) |
| TOB-SARIF | SARIF rule and occurrence helpers | ALREADY_COVERED | — | [pin](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/static-analysis/skills/sarif-parsing/resources/sarif_helpers.py) |
| SEM-TAINT | Static rule-based dataflow engine | EXCESSIVE_DEPENDENCIES | — | [pin](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/src/tainting/OSS_dataflow_tainting.ml) |
| CAI-COMPACT | Recent findings and compact handoff state | LICENSE_BLOCKED | — | [pin](https://github.com/aliasrobotics/cai/blob/6dc79257777f5f1c9500b4d2319935d34a47412e/src/cai/util/session_compact.py) |
| HEX-BRIDGE | MCP to server command-tool integration | SECURITY_BLOCKED | — | [pin](https://github.com/0x4m4/hexstrike-ai/blob/d689933ff579d839c676c82b231f8e98326c5f04/hexstrike_mcp.py) |
| HACKSYNTH | Requested source unavailable | UNVERIFIED | — | Unavailable |

Entire agent platforms remain outside this adoption roadmap. Their shared capabilities overlap existing execution, discovery, reporting or interception, or need an externally operated service, model, graph database or additional worker infrastructure.
