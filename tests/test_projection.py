import copy
import json
import os
from pathlib import Path
import subprocess
import secrets
import sys
import tempfile
import unittest

SENTINEL = secrets.token_hex(24)

SCRIPT = Path(__file__).resolve().parents[1] / "tools/evidence/project.py"


def record(**changes):
    return dict(kind="operation", producer="har", source="fixture", record_index=0,
                method="GET", scheme="https", host="api.example.invalid", base_path="/v1",
                path="/widgets/{id}", operation="widgets", tenant="tenant-a",
                api_version="v1", authentication="authenticated", response_status=200,
                parameters=[{"location": "query", "name": "q", "value": SENTINEL}],
                authorization=f"Bearer {SENTINEL}") | changes


def invoke(raw):
    return subprocess.run([sys.executable, "-I", str(SCRIPT)], input=raw,
                          capture_output=True, timeout=5, check=False)


def run_rows(*rows):
    return invoke(json.dumps({"records": rows}).encode())


class ProjectionTests(unittest.TestCase):
    def test_drop_raw_values(self):
        result = run_rows(record())
        self.assertEqual(0, result.returncode)
        self.assertNotIn(SENTINEL.encode(), result.stdout)
        self.assertEqual("1.0", json.loads(result.stdout)["schema_version"])

    def test_dedupe_and_order(self):
        a, b = record(), record(producer="postman", record_index=2)
        result = run_rows(a, b, a)
        self.assertEqual(result.stdout, run_rows(b, a).stdout)
        rows = json.loads(result.stdout)["records"]
        self.assertEqual(1, len(rows))
        self.assertEqual(2, len(rows[0]["evidence"]))

    def test_scope_boundaries(self):
        rows = [record(), record(tenant="tenant-b"), record(host="other.example.invalid"),
                record(api_version="v2"), record(operation="different"), record(port=8443)]
        result = json.loads(run_rows(*rows).stdout)["records"]
        self.assertEqual(6, len({x["value"]["id"] for x in result}))

    def test_distinct_observations(self):
        rows = json.loads(run_rows(record(), record(response_status=403)).stdout)["records"]
        self.assertEqual(2, len(rows))
        self.assertEqual(1, len({x["value"]["id"] for x in rows}))

    def test_rejects_malformed_oversized_and_duplicate_keys(self):
        malformed = SCRIPT.parents[2] / "tests/fixtures/malformed.json"
        for raw in (malformed.read_bytes(), b" " * (256 * 1024 + 1),
                    b'{"records":[],"records":[]}', b"[" * 1500, b"\xff"):
            with self.subTest(length=len(raw)):
                result = invoke(raw)
                self.assertEqual(2, result.returncode)
                self.assertEqual(b'{"error":"invalid_evidence"}\n', result.stdout)
                self.assertFalse(result.stderr)

    def test_rejects_urls_and_traversal_in_reviewed_fields(self):
        for path in ("/../private", "/x?token=secret", "/x%2fsecret", "file:///tmp"):
            self.assertEqual(2, run_rows(record(path=path)).returncode)
        self.assertEqual(2, run_rows(record(host="https://user:pw@host")).returncode)

    def test_confined_staged_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = json.dumps({"records": [record()]}).encode()
            (root / "input.json").write_bytes(raw)
            (root / "link.json").symlink_to("input.json")
            (root / "directory.json").mkdir()
            os.mkfifo(root / "fifo.json")
            (root / "oversized.json").write_bytes(b" " * (256 * 1024 + 1))

            def staged(name):
                return subprocess.run([sys.executable, "-I", str(SCRIPT), "--staged", name],
                                      cwd=root, capture_output=True, timeout=5, check=False)

            self.assertEqual(invoke(raw).stdout, staged("input.json").stdout)
            os.link(root / "input.json", root / "hardlink.json")
            for name in ("../input.json", "/input.json", "missing.json", "link.json",
                         "hardlink.json", "directory.json", "fifo.json", "oversized.json"):
                with self.subTest(name=name):
                    self.assertEqual(2, staged(name).returncode)

    def test_finding_identity_is_producer_scoped(self):
        a = dict(kind="finding", producer="scanner-a", source="fixture", record_index=1,
                 namespace="project", rule="R1", occurrence="stable-1", level="warning",
                 message=SENTINEL)
        b = copy.copy(a) | {"producer": "scanner-b"}
        result = run_rows(a, b)
        self.assertEqual(0, result.returncode)
        self.assertNotIn(SENTINEL.encode(), result.stdout)
        rows = json.loads(result.stdout)["records"]
        self.assertEqual(2, len({row["value"]["id"] for row in rows}))


if __name__ == "__main__":
    unittest.main()
