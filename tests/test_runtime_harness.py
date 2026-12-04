import contextlib
import json
import os
from pathlib import Path
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/evidence"))
from local_runner import Rejected, collect, publish_fixture
from security_boundaries import read_private_file, sbom_document, scanner_record

IMAGE = "python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
PAYLOAD = {"schema_version": "1.0", "redaction": "allowlisted-metadata", "records": []}


class LocalRunnerTests(unittest.TestCase):
    def test_exit_and_artifact_cleanup(self):
        with tempfile.TemporaryDirectory() as path:
            argv = [sys.executable, "-I", "-c", f"print({json.dumps(PAYLOAD)!r})"]
            artifact = publish_fixture(argv, path)
            self.assertEqual(PAYLOAD, json.loads(artifact.read_bytes()))
            with self.assertRaises(FileExistsError):
                publish_fixture(argv, path)
        self.assertFalse(artifact.exists())

    def test_timeout_terminates_worker(self):
        with tempfile.TemporaryDirectory() as path:
            with self.assertRaisesRegex(Rejected, "^timed_out$"):
                collect([sys.executable, "-I", "-c",
                         "import time; time.sleep(5)"], path, timeout=0.2)
            self.assertEqual([], os.listdir(path))

    def test_rejects_both_output_limits(self):
        with tempfile.TemporaryDirectory() as path:
            for stream in ("stdout", "stderr"):
                with self.subTest(stream=stream):
                    with self.assertRaisesRegex(Rejected, "^output_limit$"):
                        collect([sys.executable, "-I", "-c",
                                 f"import sys; sys.{stream}.write('x'*9000)"],
                                path, stream_limit=1024)

    def test_errors_do_not_disclose_worker_output(self):
        with tempfile.TemporaryDirectory() as path:
            sentinel = secrets.token_hex(24)
            cases = (("print('{')", "incomplete_output"),
                     (f"raise RuntimeError({sentinel!r})", "worker_failed"),
                     (f"import sys; print({sentinel!r}, file=sys.stderr)", "unexpected_stderr"))
            for code, reason in cases:
                with self.subTest(reason=reason):
                    with self.assertRaisesRegex(Rejected, f"^{reason}$") as caught:
                        publish_fixture([sys.executable, "-I", "-c", code], path)
                    self.assertNotIn(sentinel, str(caught.exception))
                    self.assertFalse((Path(path) / "inventory.json").exists())

    def test_permission_denied(self):
        with tempfile.TemporaryDirectory() as path:
            command = Path(path) / "unexecutable"
            command.write_text("fixture")
            command.chmod(stat.S_IRUSR)
            with self.assertRaisesRegex(Rejected, "^launch_failed$"):
                collect([str(command)], path)


class RemediationBoundaryTests(unittest.TestCase):
    def test_link_and_traversal_are_rejected(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "staged.json").write_text("{}")
            (root / "escape").symlink_to("/etc/passwd")
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            try:
                self.assertEqual(b"{}", read_private_file(fd, "staged.json"))
                for malformed in ("escape", "../file", "/etc/passwd"):
                    with self.assertRaises((OSError, ValueError)):
                        read_private_file(fd, malformed)
            finally:
                os.close(fd)

    def test_scanner_record_excludes_value_and_path(self):
        sentinel = secrets.token_hex(24)
        safe = scanner_record("fixture-secret-rule", "high", 1, 10)
        self.assertEqual({"rule", "level", "file_index", "line"}, safe.keys())
        with self.assertRaisesRegex(ValueError, "^unknown scanner rule$"):
            scanner_record(sentinel, "high", 1, 10)

    def test_sbom_limits_and_errors(self):
        self.assertEqual({"components": []}, sbom_document(b'{"components":[]}'))
        for data in (b" " * (256 * 1024 + 1), b"[" * 1500, b'{"x":' * 70 + b"0" + b"}" * 70,
                     b'{"x":1,"x":2}', b'{"bad":'):
            with self.subTest(length=len(data)), self.assertRaises(ValueError):
                sbom_document(data)


@unittest.skipUnless(os.environ.get("ARTEX_HAR_SOURCE") and os.environ.get("ARTEX_HAR_DEPS"),
                     "provide verified local Haralyzer source and wheel directories")
class ContainerPipelineTests(unittest.TestCase):
    def test_har_to_redacted_inventory(self):
        har_source = Path(os.environ["ARTEX_HAR_SOURCE"]).resolve()
        deps = Path(os.environ["ARTEX_HAR_DEPS"]).resolve()
        original = json.loads((ROOT / "tests/fixtures/har.json").read_bytes())
        marker = secrets.token_hex(24)
        entry = original["log"]["entries"][0]
        entry["request"]["url"] = "https://api.example.invalid/v1/widgets?token=" + marker
        entry["request"]["headers"] = [{"name": "Authorization", "value": marker}]
        entry["request"]["postData"] = {"text": marker}
        entry["response"]["content"] = {"text": marker}
        original["log"]["entries"].append(entry)
        name = "artex-evidence-" + uuid.uuid4().hex
        with tempfile.TemporaryDirectory() as path:
            temp = Path(path)
            stage = temp / "stage"
            stage.mkdir()
            code = temp / "research"
            (code / "tools/evidence").mkdir(parents=True)
            (code / "evidence").mkdir()
            for relative in ("tools/evidence/har_pipeline.py", "tools/evidence/project.py",
                             "evidence/SOURCE-MANIFEST.json"):
                shutil.copyfile(ROOT / relative, code / relative)
            upstream = temp / "upstream"
            shutil.copytree(har_source / "haralyzer", upstream / "haralyzer",
                            ignore=shutil.ignore_patterns("__pycache__"))
            wheels = temp / "deps"
            shutil.copytree(deps, wheels, ignore=shutil.ignore_patterns("__pycache__"))
            (stage / "input.json").write_text(json.dumps(original))
            for member in temp.rglob("*"):
                member.chmod(0o755 if member.is_dir() else 0o644)
            container = [
                shutil.which("docker") or "docker", "run", "--rm", "--name", name,
                "--pull", "never", "--network", "none", "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", "--user", "10001:10001",
                "--workdir", "/workspace",
            ]
            for source, target in ((code, "/research"), (upstream, "/upstream"),
                                   (wheels, "/deps"), (stage, "/workspace")):
                container += ["--mount", f"type=bind,src={source},dst={target},readonly"]
            container += [IMAGE, "python", "-IBS", "/research/tools/evidence/har_pipeline.py",
                          "/upstream", "/deps", "input.json"]
            try:
                first = publish_fixture(container, stage, timeout=20)
                artifact = first.read_bytes()
                self.assertEqual(artifact, collect(container, stage, timeout=20))
                self.assertNotIn(marker.encode(), artifact)
                result = json.loads(artifact)
                self.assertEqual(1, len(result["records"]))
                record = result["records"][0]
                self.assertEqual(2, len(record["evidence"]))
                self.assertEqual({"method": "GET", "path": "/widgets"}, record["value"]["request"])
                self.assertEqual("unknown", record["value"]["authentication"])
                (stage / "input.json").chmod(0)
                with self.assertRaisesRegex(Rejected, "^worker_failed$"):
                    collect(container, stage, timeout=20)
                self.assertEqual(artifact, first.read_bytes())
            finally:
                with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                    subprocess.run([container[0], "rm", "-f", name], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=10, check=False)
        self.assertFalse(first.exists())
