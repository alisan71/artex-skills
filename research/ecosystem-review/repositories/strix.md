# usestrix/strix

Canonical repository [usestrix/strix](https://github.com/usestrix/strix). Inspected `8215c77901eb6db6aa31aa719483460b0b9cf8a4` on `main`. Commit timestamp 2026-12-04T20:13:41Z; archived False; latest release observation v1.8.0 2026-11-30T16:36:14Z. Root license metadata `Apache-2.0`. Scope 571 tree paths and 30 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

Agent construction and session lifecycle are separate from rendering. Model limits and token estimation are explicit helpers; report coverage derives from recorded run/agent entries, not an independent coverage oracle. The dedupe module contains model-mediated comparison as well as deterministic dependency checks. [strix/agents/factory.py](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/agents/factory.py) · [strix/runtime/session_manager.py](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/runtime/session_manager.py) · [strix/llm/context_budget.py](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/llm/context_budget.py) · [strix/report/sarif.py](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/report/sarif.py)

## Dependencies, policy, and tests

[LICENSE](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/LICENSE) · [README.md](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/README.md) · [pyproject.toml](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/pyproject.toml) · [strix/config/models.py](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/strix/config/models.py)

[tests/test_context_budget.py](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/tests/test_context_budget.py) · [skills/api-security-testing/SKILL.md](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/skills/api-security-testing/SKILL.md) · [skills/application-security-testing/SKILL.md](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/skills/application-security-testing/SKILL.md) · [skills/managed-pentesting-with-strix/SKILL.md](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/skills/managed-pentesting-with-strix/SKILL.md) · [skills/owasp-top-10-testing/SKILL.md](https://github.com/usestrix/strix/blob/8215c77901eb6db6aa31aa719483460b0b9cf8a4/skills/owasp-top-10-testing/SKILL.md) Tests were read as evidence only.

## Boundaries and disposition

Keep only budget metadata, coverage labeling and SARIF formatting patterns. Do not adopt hosted scanning, worker control, task decomposition or model-based deduplication. Context compression guarantees and durable human approvals are unverified.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified. Across the requested architecture dimensions, capabilities beyond the positive source observations are unverified. In particular, no complete provider, budget accounting, cancellation, isolation, and approval path was exercised. Missing implementation evidence is not evidence of absence.
