---
name: api-test-case-generator
description: Generate deterministic synthetic API scenario definitions for isolated fixtures.
compatibility: Linux, Python 3 and libseccomp.so.2 with the ARTEX API evidence bundle.
---

Use the fixed offline command `python3 -IBS /fixture/tools/evidence/api_testing.py api-test-case-generator --staged input.json` from the worker directory. The trusted launcher sets the executable path and stages one private regular file. For local stdin use, omit `--staged input.json`.

Use the [API Testing Evidence v1.0 interface](../../evidence/API-TESTING.md). Inspect the exit code, timeout and truncation flags before consuming stdout. This Skill works only with local evidence and definitions. Use synthetic aliases and fixtures.
