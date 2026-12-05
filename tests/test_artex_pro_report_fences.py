import json
from pathlib import Path
import secrets
import subprocess
import sys
import unittest

SCRIPT = (Path(__file__).resolve().parents[1]
          / "adopted/artex-pro/reporting/markdown_fences.py")


def run(raw):
    return subprocess.run([sys.executable, "-IBS", str(SCRIPT)], input=raw,
                          capture_output=True, timeout=5, check=False)


class MarkdownFencesTests(unittest.TestCase):
    def test_summary_is_deterministic_and_emits_no_report_text(self):
        marker = secrets.token_hex(24)
        raw = f"# Finding\n```text\n{marker}\n```\n~~~\n{marker}\n~~~\n".encode()
        result = run(raw)
        self.assertEqual(0, result.returncode)
        self.assertEqual(run(raw).stdout, result.stdout)
        self.assertFalse(result.stderr)
        self.assertNotIn(marker.encode(), result.stdout)
        self.assertEqual({"balanced_fences": True, "closed_fence_count": 2,
                          "narrative_line_count": 1}, json.loads(result.stdout))

    def test_unclosed_fence_fails(self):
        result = run(b"# Finding\n````\nsample\n```\n")
        self.assertEqual(1, result.returncode)
        self.assertFalse(json.loads(result.stdout)["balanced_fences"])

    def test_oversized_and_invalid_utf8_fail(self):
        for raw, error in ((b"x" * (256 * 1024 + 1), "input_size_limit"),
                           (b"\xff", "invalid_utf8")):
            with self.subTest(error=error):
                result = run(raw)
                self.assertEqual(2, result.returncode)
                self.assertEqual({"error": error}, json.loads(result.stdout))
                self.assertFalse(result.stderr)

    def test_empty_is_valid(self):
        result = run(b"")
        self.assertEqual(0, result.returncode)
        self.assertEqual(0, json.loads(result.stdout)["closed_fence_count"])
