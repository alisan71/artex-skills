# protectai/vulnhuntr

Canonical repository [protectai/vulnhuntr](https://github.com/protectai/vulnhuntr). Inspected `ead88c5adba4279dae5c56d65124c530a9a1c5ae` on `main`. Commit timestamp 2025-02-06T18:04:14Z; archived False; latest release observation unverified . Root license metadata `AGPL-3.0`. Scope 15 tree paths and 10 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

SymbolExtractor uses Jedi lookup and source extraction to build related definition context. The main analysis and provider modules make end-to-end findings model-dependent; the symbol lookup has a separable source-level boundary. [vulnhuntr/symbol_finder.py](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/vulnhuntr/symbol_finder.py) · [vulnhuntr/LLMs.py](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/vulnhuntr/LLMs.py) · [vulnhuntr/__main__.py](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/vulnhuntr/__main__.py) · [pyproject.toml](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/pyproject.toml)

## Dependencies, policy, and tests

[LICENSE](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/LICENSE) · [README.md](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/README.md) · [pyproject.toml](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/pyproject.toml) · [requirements.txt](https://github.com/protectai/vulnhuntr/blob/ead88c5adba4279dae5c56d65124c530a9a1c5ae/requirements.txt)

No separate relevant tests located within the inspected selection; see the source references above. Tests were read as evidence only.

## Boundaries and disposition

Reference only pending AGPL review. Symbol lookup is not whole-program taint analysis or proof of reachability. Use a bounded read-only code snapshot and reject out-of-root resolution.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified. Across the requested architecture dimensions, capabilities beyond the positive source observations are unverified. In particular, no complete provider, budget accounting, cancellation, isolation, and approval path was exercised. Missing implementation evidence is not evidence of absence.
