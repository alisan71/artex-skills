# semgrep/semgrep

Canonical repository [semgrep/semgrep](https://github.com/semgrep/semgrep). Inspected `f769b01a94fbe8cb4f71bc71a6590f37c0596b0a` on `develop`. Commit timestamp 2026-12-02T22:08:51Z; archived False; latest release observation v1.188.0 2026-12-02T23:44:24Z. Root license metadata `LGPL-2.1`. Scope 13086 tree paths and 26 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

OCaml analysis implements taint propagation; the Python CLI and SARIF formatter handle policy, matching metadata and interchange. Taint analysis is rule and engine dependent, separate from finding confirmation. [src/tainting/OSS_dataflow_tainting.ml](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/src/tainting/OSS_dataflow_tainting.ml) · [cli/src/semgrep/formatter/sarif.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/src/semgrep/formatter/sarif.py) · [cli/src/semgrep/rule_match.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/src/semgrep/rule_match.py) · [cli/tests/default/e2e/test_output_sarif.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/tests/default/e2e/test_output_sarif.py)

## Dependencies, policy, and tests

[LICENSE](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/LICENSE) · [README.md](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/README.md) · [SECURITY.md](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/SECURITY.md) · [cli/pyproject.toml](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/pyproject.toml) · [cli/src/semgrep/config_resolver.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/src/semgrep/config_resolver.py) · [cli/tests/default/unit/test_config_resolver.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/tests/default/unit/test_config_resolver.py)

[cli/tests/default/e2e/targets/basic/metavariable-regex-multi-rule.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/tests/default/e2e/targets/basic/metavariable-regex-multi-rule.py) · [cli/tests/default/unit/test_config_resolver.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/tests/default/unit/test_config_resolver.py) · [cli/tests/default/unit/test_dependency_aware_rule.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/tests/default/unit/test_dependency_aware_rule.py) · [cli/tests/default/unit/test_filter_exclude_rule.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/tests/default/unit/test_filter_exclude_rule.py) · [cli/tests/default/unit/test_join_rule.py](https://github.com/semgrep/semgrep/blob/f769b01a94fbe8cb4f71bc71a6590f37c0596b0a/cli/tests/default/unit/test_join_rule.py) Tests were read as evidence only.

## Boundaries and disposition

Use a bounded offline adapter to existing approved Semgrep only when a local binary and rule license are independently pinned. Prefer pre-existing SARIF when available; exclude registry fetching and vendor-dependent features.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified.
