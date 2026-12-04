# ARTEX implementation evidence

BaaRai describes its ARTEX repository as a community continuation. The referenced original Autumn-27/ARTEX returned HTTP 404. This is a version-specific reference implementation and authority over the wider ecosystem remains unverified.

- [Skill upload test](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/skill_upload_test.go#L134-L155) asserts installation of a skill document, a reference and a script from an archive.
- [Frontmatter test](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/server/skill_frontmatter_test.go#L32-L74) exercises YAML scalar round trips.
- [Skill index tests](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/agent/skill_index_test.go#L9-L85) cover a bounded index and system-context injection.
- [MCP transport implementation](https://github.com/BaaRai/ARTEX/blob/0c818cad9d1814454114454a7bafb90535301d85/mcphttp/ssrf.go#L82-L123) provides evidence for outbound transport controls in this build. Runtime and deployment settings remain unverified.
