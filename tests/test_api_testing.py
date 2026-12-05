"""Independent synthetic fixtures through every offline skill entry point."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools" / "evidence"
sys.path.insert(0, str(TOOLS))
from api_inventory import operation
from api_testing import SKILLS

REF = {"producer": "fixture", "source": "run", "record_index": 0}
ARTIFACT = {**REF, "sha256": "a" * 64, "record_count": 8, "kind": "execution"}
AUTH = {"principal": "alice", "role": "reader", "tenant": "one", "session": "synthetic"}
OP = {"method": "GET", "path": "/widgets/{id}",
      "parameters": [{"location": "path", "name": "id", "type": "string", "required": True}]}
ENDPOINT = operation("fixture", OP)["endpoint_id"]
SCENARIO = {"endpoint_id": ENDPOINT, "category": "valid", "authentication": AUTH,
            "parameters": [{"location": "path", "name": "id"}]}


class ApiTestingTests(unittest.TestCase):
    def invoke(self, skill, raw=None, args=(), cwd=None, **data):
        if raw is None:
            raw = json.dumps({"schema_version": "api-testing/1.0", "target": "fixture",
                              "redaction": "allowlisted-metadata", "assessment_id": "test",
                              **data}).encode()
        return subprocess.run([sys.executable, "-IBS", str(TOOLS / "api_testing.py"), skill, *args],
                              input=raw, capture_output=True, timeout=8, cwd=cwd)

    def skill(self, name, **data):
        result = self.invoke(name, **data)
        self.assertEqual((result.returncode, result.stderr), (0, b""), result.stdout)
        return json.loads(result.stdout)

    def execution(self, **overrides):
        return {**SCENARIO, "timestamp": "2026-01-01T00:00:00Z", "expected_result": "PASS",
                "actual_result": "PASS", "assertions": ["PASS"], "execution_status": "COMPLETED",
                "evidence": [REF], **overrides}

    def test_inventory_formats_and_method_identity(self):
        projection = {"schema_version": "1.0", "redaction": "allowlisted-metadata",
                      "records": [{"kind": "operation", "value": {"base_path": "/",
                                   "request": {"method": "GET", "path": "/widgets/{item}"},
                                   "parameters": []}, "evidence": [REF]}]}
        contract = {"source": "spec", "document": {"paths": {"/widgets/{entry}":
                    {"post": {"parameters": [{"name": "entry", "in": "path",
                                              "required": True, "schema": {"type": "integer"}}]}}}}}
        options = {"operations": [OP], "openapi": [contract], "projections": [projection]}
        result = self.skill("api-coverage-analyzer", **options)
        self.assertEqual({r["method"] for r in result["operations"]}, {"GET", "POST"})
        get = next(r for r in result["operations"] if r["method"] == "GET")
        self.assertEqual(get["endpoint_id"], ENDPOINT)
        self.assertEqual(get["evidence"], [REF])
        self.assertEqual(self.invoke("api-coverage-analyzer", **options).stdout,
                         self.invoke("api-coverage-analyzer", **options).stdout)

    def test_execution_verdicts_and_parameter_coverage(self):
        scans = [({}, [ARTIFACT], "VERIFIED"), ({"assertions": []}, [ARTIFACT], "EXECUTED"),
                 ({"assertions": ["PASS", "FAIL"]}, [ARTIFACT], "FAILED"),
                 ({"execution_status": "INTERRUPTED"}, [ARTIFACT], "FAILED"),
                 ({}, [], "UNKNOWN")]
        for attributes, registry, status in scans:
            with self.subTest(status=status):
                report = self.skill("api-coverage-analyzer", operations=[OP], artifacts=registry,
                                    executions=[self.execution(**attributes)])
                self.assertEqual(report["executions"][0]["status"], status)
                self.assertEqual(bool(report["coverage"][0]["untested_parameters"]),
                                 status == "UNKNOWN")

    def test_har_reviewed_mapping_and_redaction(self):
        entry = {"request": {"method": "get", "url": "https://example.invalid:443/widgets/SECRET?token=SECRET",
                             "headers": [{"name": "Authorization", "value": "SECRET"}]},
                 "response": {"status": 200, "content": {"mimeType": "APPLICATION/JSON; charset=utf-8",
                                                         "text": "SECRET"}}}
        captures = [{"source": source, "har": {"log": {"entries": [entry]}}}
                    for source in ("capture-a", "capture-b")]
        result = self.skill("haralyzer", routes=[OP], captures=captures, origin="https://example.invalid")
        self.assertNotIn("SECRET", json.dumps(result))
        self.assertEqual(len(result["operations"]), 1)
        self.assertEqual(len(result["operations"][0]["evidence"]), 2)
        self.assertEqual(result["observations"][0]["response_content_type"], "application/json")

    def test_har_schema_observations_do_not_retain_members(self):
        entry = {"request": {"method": "POST", "url": "https://example.invalid/widgets",
                             "postData": {"mimeType": "application/json",
                                          "text": '{"SECRET":1,"private":{"nested":"SECRET"}}'}},
                 "response": {"status": 201,
                              "content": {"mimeType": "application/json", "text": '["SECRET",true]'}}}
        report = self.skill("haralyzer", origin="https://example.invalid",
                            routes=[{"method": "POST", "path": "/widgets"}],
                            captures=[{"source": "fixture", "har": {"log": {"entries": [entry]}}}])
        self.assertNotIn("SECRET", json.dumps(report))
        observation = report["observations"][0]
        self.assertEqual(observation["request_schema_observation"],
                         {"type": "object", "member_types": ["integer", "object"]})
        self.assertEqual(observation["response_schema_observation"],
                         {"type": "array", "member_types": ["boolean", "string"]})

    def test_response_schema_change_is_detected_without_execution(self):
        def spec(kind):
            schema = {"type": "object", "properties": {"state": {"type": kind}},
                      "description": "SECRET"}
            response = {"content": {"application/json": {"schema": schema}}}
            return {"source": "spec", "document": {"paths": {"/widgets/{id}":
                    {"get": {"responses": {"200": response}}}}}}

        analysis = self.skill("api-coverage-analyzer", openapi=[spec("string")])
        self.assertNotIn("SECRET", json.dumps(analysis))
        self.assertEqual(analysis["operations"][0]["endpoint_id"], ENDPOINT)
        self.assertEqual(analysis["coverage"][0]["execution_status"], "NOT_TESTED")
        report = self.skill("api-regression-completion-auditor", openapi=[spec("number")],
                            previous={"openapi": [spec("string")]})
        self.assertEqual(report["changed_contracts"], [ENDPOINT])

    def test_missing_and_invalid_exec_evidence_are_distinct(self):
        for evidence, expected in [([], "MISSING"), ([REF], "INVALID")]:
            report = self.skill("api-coverage-analyzer", operations=[OP],
                                executions=[self.execution(evidence=evidence)])
            self.assertEqual(report["executions"][0]["evidence_status"], expected)
            self.assertEqual(report["executions"][0]["status"], "UNKNOWN")

    def test_generator_plans_never_become_execution(self):
        result = self.skill("api-test-case-generator", operations=[OP], authentication=AUTH)
        self.assertTrue(result["scenarios"])
        self.assertTrue(all(r["status"] == "PLANNED" for r in result["scenarios"]))
        coverage = self.skill("api-coverage-analyzer", operations=[OP], scenarios=result["scenarios"])
        self.assertEqual(coverage["coverage"][0]["execution_status"], "NOT_TESTED")
        self.assertEqual(coverage["executions"], [])

    def test_generator_reviewed_constraints(self):
        result = self.skill("api-test-case-generator", operations=[OP], authentication=AUTH,
                            constraints=[{**SCENARIO, "minimum": 0, "maximum": 9,
                                          "enum": ["synthetic-out-of-enum-0", "SECRET"]}])
        plans = {plan["category"]: plan for plan in result["scenarios"]}
        self.assertEqual(plans["boundary"]["synthetic_input"],
                         {"below_minimum": -1, "minimum": 0, "maximum": 9, "above_maximum": 10})
        self.assertEqual(plans["invalid-enum"]["synthetic_input"],
                         {"value": "synthetic-out-of-enum-1"})
        self.assertNotIn("SECRET", json.dumps(result))

    def test_aliased_artifact_cannot_verify_multiple_scenarios(self):
        alias = {**ARTIFACT, "source": "aliased"}
        result = self.invoke("api-coverage-analyzer", operations=[OP], artifacts=[ARTIFACT, alias],
                             executions=[self.execution(),
                                         self.execution(variant="second", evidence=[{**REF, "source": "aliased"}])])
        self.assertEqual(result.returncode, 2)

    def test_execution_record_cannot_verify_multiple_scenarios(self):
        result = self.invoke("api-coverage-analyzer", operations=[OP], artifacts=[ARTIFACT],
                             executions=[self.execution(), self.execution(variant="second")])
        self.assertEqual(result.returncode, 2)

    def test_authorization_requires_data_and_effect_checks(self):
        check = {"endpoint_id": ENDPOINT, "authentication": AUTH, "resource_owner": "bob",
                 "resource": "widget", "resource_tenant": "two", "expected_access": "DENY"}
        for skill in ("api-authorization-auditor", "authorization-matrix"):
            for options, verdict in [({}, "NOT_TESTED"),
                                     ({"http_status": 403, "evidence": [REF]}, "UNKNOWN"),
                                     ({"http_status": 403, "evidence": [REF], "observed_access": "DENY",
                                       "data_check": "PASS"}, "UNKNOWN"),
                                     ({"http_status": 403, "evidence": [REF], "observed_access": "DENY",
                                       "data_check": "FAIL", "side_effect_check": "PASS"}, "FAIL"),
                                     ({"http_status": 403, "evidence": [REF], "observed_access": "DENY",
                                       "data_check": "PASS", "side_effect_check": "PASS"}, "PASS")]:
                result = self.skill(skill, operations=[OP], artifacts=[ARTIFACT], checks=[{**check, **options}])
                self.assertEqual(result["results"][0]["verdict"], verdict)
                self.assertEqual(result["results"][0]["resource_tenant"], "two")

    def test_workflow_observations_and_cleanup(self):
        common = {"endpoint_id": ENDPOINT, "authentication": AUTH}
        steps = [{**common, "step": "create", "from": "absent", "to": "present"},
                 {**common, "step": "remove", "from": "present", "to": "absent",
                  "purpose": "cleanup", "depends_on": ["create"]}]
        create = {"step": "create", "before": "absent", "after": "present", "evidence": [REF]}
        remove = {"step": "remove", "before": "present", "after": "absent",
                  "evidence": [{**REF, "record_index": 1}]}
        common = {"operations": [OP], "artifacts": [ARTIFACT], "steps": steps, "initial_state": "absent"}
        for observations, verdict, clean in [([create, remove], "VERIFIED", "VERIFIED"),
                                             ([create], "VERIFIED", "UNKNOWN"),
                                             ([remove], "FAILED", "UNKNOWN")]:
            result = self.skill("stateful-api-workflow-tester", observations=observations, **common)
            self.assertEqual(result["results"][0]["status"], verdict)
            self.assertEqual(result["cleanup"], clean)

    def test_regression_and_completion(self):
        previous = {"operations": [OP], "artifacts": [ARTIFACT], "requirements": [SCENARIO],
                    "executions": [self.execution()]}
        unchanged = self.skill("api-regression-completion-auditor", previous=previous, **previous)
        self.assertFalse(unchanged["complete"])
        self.assertTrue(unchanged["stale_historical_tests"])
        fresh = {"timestamp": "2026-01-02T00:00:00Z", "evidence": [{**REF, "record_index": 1}]}
        repeated = {**previous, "executions": [self.execution(**fresh)]}
        self.assertTrue(self.skill("api-regression-completion-auditor", previous=previous,
                                   **repeated)["complete"])
        failed = {**previous, "executions": [self.execution(actual_result="FAIL", **fresh)]}
        report = self.skill("api-regression-completion-auditor", previous=previous, **failed)
        self.assertFalse(report["complete"])
        self.assertEqual(report["regressions"], report["unresolved_failures"])
        missing = self.skill("api-regression-completion-auditor", previous=previous, operations=[OP])
        self.assertTrue(missing["missing_historical_tests"])
        self.assertTrue(missing["dropped_requirements"])

    def test_browser_and_finding_adapters(self):
        result = self.skill("browser-controls", responses=[{"headers": [
            {"name": "Content-Security-Policy", "value": "frame-ancestors 'none'; script-src SECRET"},
            {"name": "X-Frame-Options", "value": "SAMEORIGIN"},
            {"name": "X-Content-Type-Options", "value": "nosniff"}]}])
        self.assertTrue(result["responses"][0]["framing_conflict"])
        self.assertNotIn("SECRET", json.dumps(result))
        sarif = {"tool": {"driver": {"name": "scanner"}}, "results": [
            {"ruleId": "rule", "message": {"text": "SECRET"}},
            {"ruleId": "rule", "message": {"text": "SECRET"}}]}
        result = self.skill("sarif-helpers", sarif=[{"producer": "fixture", "source": "scan",
                                                    "document": {"runs": [sarif]}}])
        self.assertEqual(len(result["findings"]), 2)
        self.assertNotIn("SECRET", json.dumps(result))
        finding = {"finding_id": result["findings"][0]["finding_id"], "severity": "medium",
                   "confidence": "unknown", "status": "UNVERIFIED"}
        self.assertEqual(self.skill("findings-validator", findings=[finding])["findings"][0]["status"],
                         "UNVERIFIED")
        rejected = self.invoke("findings-validator", findings=[{**finding, "status": "CONFIRMED"}])
        self.assertEqual(rejected.returncode, 2)

    def test_coverage_validator_rejects_claim_without_run(self):
        result = self.skill("coverage-validator", operations=[OP], scenarios=[SCENARIO],
                            claims=[{"endpoint_id": ENDPOINT, "execution_status": "VERIFIED"}])
        self.assertFalse(result["valid"])
        self.assertEqual(result["inconsistent_claims"], [ENDPOINT])

    def test_malformed_and_oversized_input_across_entry_points(self):
        invalid = [b'{"SECRET":', b'\xff', b'{"a":1,"a":2}', b'{"n":NaN}',
                   b"[" * 33 + b"]" * 33, b"x" * (256 * 1024 + 1)]
        for skill in SKILLS:
            for payload in invalid:
                with self.subTest(skill=skill, payload=payload[:12]):
                    result = self.invoke(skill, raw=payload)
                    self.assertEqual((result.returncode, result.stdout, result.stderr),
                                     (2, b'{"error":"invalid_api_evidence"}\n', b""))

    def test_staged_file_links_and_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            stage = Path(directory)
            (stage / "link.json").symlink_to(stage / "secret.json")
            (stage / "secret.json").write_text("SECRET")
            for name in ("link.json", "../secret.json"):
                result = self.invoke("haralyzer", args=("--staged", name), cwd=stage)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(b"SECRET", result.stdout + result.stderr)

    def test_shared_runtime_blocks_network_and_exec(self):
        script = """
import errno, os, socket, sys
sys.path.insert(0, sys.argv[1])
from har_pipeline import restrict_process
restrict_process()
for action in (socket.socket, lambda: os.execv('/bin/true', ['/bin/true']), os.fork):
    try:
        action()
    except PermissionError as error:
        assert error.errno == errno.EPERM
    else:
        raise AssertionError('unrestricted syscall')
"""
        result = subprocess.run([sys.executable, "-IBS", "-c", script, str(TOOLS)],
                                capture_output=True, timeout=5)
        self.assertEqual((result.returncode, result.stderr), (0, b""))


if __name__ == "__main__":
    unittest.main()
