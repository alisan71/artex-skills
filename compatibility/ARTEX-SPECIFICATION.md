# ARTEX specification evidence

The pinned BaaRai/ARTEX implementation replaces its Norma module with BaaRai/Norma v0.4.13. Its source was independently resolved and pinned. The original ARTEX repository returned HTTP 404. The traced contract applies to the pinned community build. [BaaRai/ARTEX go.mod](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/go.mod#L83)

The management API registers skill management routes as authenticated. Its wrapper checks that discovered skill paths stay within their configured roots before calling the dependency loader. The upload path finds the skill directory by its SKILL.md, extracts into a temporary directory and checks path and size limits. [Routes](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/server.go#L1061-L1074) · [Path confinement](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/pathconfine.go#L222-L265) · [Upload](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/server_mgmt.go#L1576-L1725)

Norma discovers immediate skill directories and standalone Markdown. It recognizes name, description, license, compatibility, usage hints and MCP metadata. Parse failure can fall back to the directory name with metadata absent. [Loader and parser](https://github.com/BaaRai/Norma/blob/ab72477cc131c52c93dc843f4513c8e280a821c8/skill/skill.go#L207-L289)

The Skill tool receives a name and optional context string. It inserts the skill body as guidance, substitutes the skill-directory marker and invokes a host hook. It returns an acknowledgement without starting a companion program. The traced host restores prior skill-gated MCP visibility on session resume. [Skill tool](https://github.com/BaaRai/Norma/blob/ab72477cc131c52c93dc843f4513c8e280a821c8/skill/skill.go#L100-L160) · [MCP visibility](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/agent/deferred.go#L78-L100)

Skill registration and invocation are supported by source evidence. Deployment-wide access control, per-tool approval, companion staging and runtime behavior remain open.
