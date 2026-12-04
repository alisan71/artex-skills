# Narrow remediation proposals

The tests exercise independent boundary controls. The vulnerable upstream implementations remain unpatched in this repository and their findings remain open.

- **SEC-001**. Anchor reads to a directory descriptor. For explicit single-file inputs, reject path separators, refuse links at the final open, validate the opened descriptor as regular and single-link, and cap both the recorded size and actual bytes read. For the recursive scanner, repeat descriptor-relative, no-link traversal at every directory level before opening each file. Test direct and recursive inputs separately. The [original fixture controls](../../tools/evidence/security_boundaries.py) cover single-file reads only.
- **SEC-002**. Remove matched text from the information passed to either formatter. Project rule ID, severity and a bounded location identifier only. Treat a path-to-identifier mapping as private evidence, and test text and JSON formatters with generated sentinels. The original control emits a fixed rule alias and an opaque file index.
- **SEC-003**. Cap incoming bytes before attempting to decode JSON, reject excessive nesting and duplicate keys, and emit a fixed error for decode or depth failures. Use the same boundary for every file-backed entry point. The independent guard checks malformed, oversized and deeply nested inputs.

Verify changes against each exact upstream commit and all affected entry points before reconsidering the findings. No third-party implementation or patch text was redistributed.
