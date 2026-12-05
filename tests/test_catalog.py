"""Cross-check the catalog against both Skill execution surfaces."""
import ast
from collections import Counter
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/catalog/build.py"
SPEC = importlib.util.spec_from_file_location("catalog_builder", SCRIPT)
CATALOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CATALOG)


class CatalogTests(unittest.TestCase):
    def test_repository_cohorts_and_review_pins(self):
        doc = CATALOG.catalog()
        rows = doc["repositories"]
        self.assertEqual(Counter(row["cohort"] for row in rows),
                         {"initial": 35, "follow-up": 9, "later-dependency": 3})
        self.assertEqual(sum(row["identity"] == "REDIRECT" for row in rows), 2)
        self.assertEqual(sum(row["pinned_tree"]["status"] == "NO_PIN" for row in rows), 2)
        self.assertEqual(sum(row["pinned_tree"]["path_counts"].get("skill_manifests", 0)
                             for row in rows), 3450)
        self.assertEqual(len(doc["historical_references"]), 11)

    def test_modes_match_native_and_offline_dispatchers(self):
        source = ast.parse((ROOT / "tools/evidence/api_testing.py").read_text())
        modes = next(node.value for node in source.body if isinstance(node, ast.Assign)
                     and any(isinstance(target, ast.Name) and target.id == "SKILLS" for target in node.targets))
        self.assertEqual({key.value for key in modes.keys},
                         CATALOG.LOCAL.keys() | {mode for _, mode in CATALOG.MODES.values()})
        go = (ROOT / "integrations/artex/api_evidence.go").read_text()
        native = go.split("var apiModes =", 1)[1].split("}", 1)[0]
        self.assertEqual(set(re.findall(r'"([a-z-]+)"\s*:\s*true', native)), CATALOG.LOCAL.keys())

    def test_stage_bundle_executes_and_preserves_existing_destination(self):
        with tempfile.TemporaryDirectory() as parent:
            stage = Path(parent) / "bundle"
            command = [sys.executable, str(SCRIPT), "--stage-bundle", str(stage)]
            subprocess.run(command, check=True, capture_output=True)
            expected = {ref["path"] for ref in CATALOG.catalog()["local_bundle"]["files"]}
            self.assertEqual({path.relative_to(stage).as_posix() for path in stage.rglob("*")
                              if path.is_file()}, expected)
            protected = subprocess.run(command, capture_output=True)
            self.assertEqual(protected.returncode, 2)
            result = subprocess.run([sys.executable, "-IBS", str(stage / "tools/evidence/api_testing.py"),
                                     "api-coverage-analyzer"],
                                    input=b'{"schema_version":"api-testing/1.0","redaction":"allowlisted-metadata",'
                                          b'"target":"fixture","assessment_id":"fixture"}',
                                    capture_output=True, check=True, timeout=8)
            self.assertEqual(json.loads(result.stdout)["executions"], [])

    def test_metadata_rejects_undeclared_privilege(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "SKILL.md"
            path.write_text(f"---\nname: {path.parent.name}\ndescription: fixture\ncompatibility: Linux\n"
                            "mcps: unrestricted\n---\nbody\n")
            with self.assertRaises(ValueError):
                CATALOG.skill_metadata(path)


if __name__ == "__main__":
    unittest.main()
