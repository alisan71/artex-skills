# trailofbits/skills

Canonical repository [trailofbits/skills](https://github.com/trailofbits/skills). Inspected `149d7b21f4067765b82e67029730b42d228ef4b4` on `main`. Commit timestamp 2026-11-12T17:48:47Z; archived False; latest release observation unverified . Root license metadata `CC-BY-SA-4.0`. Scope 1660 tree paths and 46 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

Reviewed bundles contain declarative review guidance and distinct executable helpers for stable artifact handling. SARIF, C review assembly and review-context guidance are different contracts; frontmatter does not enforce sandbox permissions. [plugins/static-analysis/skills/sarif-parsing/resources/sarif_helpers.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/static-analysis/skills/sarif-parsing/resources/sarif_helpers.py) · [plugins/c-review/scripts/assemble_findings.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/c-review/scripts/assemble_findings.py) · [plugins/c-review/scripts/generate_sarif.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/c-review/scripts/generate_sarif.py) · [plugins/audit-context-building/skills/audit-context-building/SKILL.md](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/audit-context-building/skills/audit-context-building/SKILL.md)

## Dependencies, policy, and tests

[LICENSE](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/LICENSE) · [README.md](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/README.md)

[plugins/c-review/tests/test_assemble_findings.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/c-review/tests/test_assemble_findings.py) · [plugins/c-review/tests/test_generate_sarif.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/c-review/tests/test_generate_sarif.py) · [plugins/dimensional-analysis/tests/validate_findings.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/dimensional-analysis/tests/validate_findings.py) · [plugins/rust-review/scripts/test_generate_sarif.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/rust-review/scripts/test_generate_sarif.py) · [plugins/static-analysis/skills/sarif-parsing/resources/test_sarif_helpers.py](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/static-analysis/skills/sarif-parsing/resources/test_sarif_helpers.py) Tests were read as evidence only.

## Boundaries and disposition

Retain current SARIF adoption reference. Audit context and differentiated reporting are defensive candidates subject to CC-BY-SA attribution/share-alike and file-specific review. Inspect companion scripts separately from prompts.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified.
