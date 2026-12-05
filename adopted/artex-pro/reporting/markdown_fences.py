# SPDX-License-Identifier: AGPL-3.0-only
# Derived from wpsec/ARTEX-Pro contributors, tools/report-eval/evaluate.py.
# Source commit 1bc088e1a0edab7db58d6eaafa63c58dda3dfef6.
# Modified 2026-12-05: isolated markdown_parts and added a bounded metadata CLI.
"""Summarize Markdown fence structure without emitting report content."""

import json
import re
import sys

MAX_BYTES = 256 * 1024


def markdown_parts(report):
    narrative, code_blocks = [], []
    fence, block = None, []
    for line in report.splitlines():
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*", line.strip()):
                code_blocks.append("\n".join(block))
                fence, block = None, []
            else:
                block.append(line)
            continue
        opened = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if opened:
            fence = opened.group(1)
        else:
            narrative.append(line)
    return "\n".join(narrative), code_blocks, fence is None


def main():
    raw = sys.stdin.buffer.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        print('{"error":"input_size_limit"}')
        return 2
    try:
        report = raw.decode("utf-8")
    except UnicodeDecodeError:
        print('{"error":"invalid_utf8"}')
        return 2
    narrative, code_blocks, balanced = markdown_parts(report)
    print(json.dumps({
        "balanced_fences": balanced,
        "closed_fence_count": len(code_blocks),
        "narrative_line_count": len(narrative.splitlines()),
    }, sort_keys=True))
    return 0 if balanced else 1


if __name__ == "__main__":
    sys.exit(main())
