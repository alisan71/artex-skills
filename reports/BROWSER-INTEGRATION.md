# Browser integration assessment

The browser skill distinguishes Playwright CLI artifacts from interactive Browser MCP. It depends on a preinstalled runtime. The image build installs floating Playwright CLI, MCP and browser packages, so the exact dependency closure and redistribution obligations cannot be verified from this pin. [Skill metadata](https://github.com/wpsec/ARTEX-Pro/blob/1bc088e1a0edab7db58d6eaafa63c58dda3dfef6/skills/playwright-cli/SKILL.md) · [Build](https://github.com/wpsec/ARTEX-Pro/blob/1bc088e1a0edab7db58d6eaafa63c58dda3dfef6/Dockerfile)

The existing local HAR pipeline is ready for previously captured synthetic evidence. Browser navigation, route and form discovery, session management and fresh HAR capture were not exercised in Phase 8. Keep capture inputs and browser state outside public artifacts. A browser producer remains a separate integration boundary.
