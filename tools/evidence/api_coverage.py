"""API testing evidence, coverage accounting and completion checks."""
from datetime import datetime
import re

import project as p
from api_inventory import inventory, references, rows

CATEGORIES = {
    "valid", "missing-required", "invalid-type", "boundary", "empty", "null",
    "invalid-enum", "additional-property", "content-type", "response-schema",
    "error-handling", "pagination", "filtering", "idempotency", "authorization", "workflow",
}
HEX = re.compile("[0-9a-f]{64}")
TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
RESULTS = {"PASS", "FAIL", "UNKNOWN"}


def digest(value):
    if not isinstance(value, str) or not HEX.fullmatch(value):
        raise ValueError("invalid digest")
    return value


def context(value):
    value = p.object_value(value)
    return {key: p.alias(value.get(key)) for key in ("principal", "role", "tenant", "session")}


def scope(row, endpoints):
    endpoint = endpoints.get(digest(row.get("endpoint_id")))
    if endpoint is None:
        raise ValueError("unknown endpoint")
    category = p.choice(row.get("category"), CATEGORIES)
    auth = context(row.get("authentication"))
    known = {(r["location"], r["name"]) for r in endpoint["parameters"]}
    parameters = set()
    for item in rows(row, "parameters", 64):
        key = (p.alias(item.get("location")), p.alias(item.get("name")))
        if key not in known:
            raise ValueError("unknown parameter")
        parameters.add(key)
    return {"endpoint_id": endpoint["endpoint_id"], "category": category,
            "authentication": auth, "parameters": [{"location": loc, "name": name}
                                                    for loc, name in sorted(parameters)]}


def scenario(row, endpoints):
    result = scope(row, endpoints)
    result["variant"] = p.alias(row.get("variant", "default"))
    result["scenario_id"] = p.stable_id([result])
    if "scenario_id" in row and row["scenario_id"] != result["scenario_id"]:
        raise ValueError("scenario ID mismatch")
    return result


def registry(doc):
    records = {}
    for artifact in rows(doc, "artifacts"):
        ref = (p.alias(artifact.get("producer")), p.alias(artifact.get("source")))
        if ref in records:
            raise ValueError("duplicate artifact")
        records[ref] = {"sha256": digest(artifact.get("sha256")),
                        "kind": p.choice(artifact.get("kind"), {"execution", "discovery", "finding"}),
                        "record_count": artifact.get("record_count")}
        count = records[ref]["record_count"]
        if type(count) is not int or not 1 <= count <= 1_000_001:
            raise ValueError("invalid record count")
    return records


def linked(refs, artifacts, kind):
    for ref in refs:
        artifact = artifacts.get((ref["producer"], ref["source"]))
        if (artifact is None or artifact["kind"] != kind
                or ref["record_index"] >= artifact["record_count"]):
            return False
    return bool(refs)


def execution(row, endpoints, artifacts):
    result = scenario(row, endpoints)
    timestamp = row.get("timestamp")
    if not isinstance(timestamp, str) or not TIMESTAMP.fullmatch(timestamp):
        raise ValueError("invalid UTC timestamp")
    datetime.fromisoformat(timestamp[:-1] + "+00:00")
    evidence = references(row)
    finding_refs = references(row, "finding_refs")
    if finding_refs and not linked(finding_refs, artifacts, "finding"):
        raise ValueError("unlinked finding")
    expected = p.choice(row.get("expected_result"), {"PASS"})
    actual = p.choice(row.get("actual_result"), RESULTS)
    assertions = [p.choice(a, RESULTS) for a in p.array(row.get("assertions", []), 64)]
    status = p.choice(row.get("execution_status"), {"COMPLETED", "ERROR", "INTERRUPTED"})
    verdict = "UNKNOWN"
    valid_evidence = linked(evidence, artifacts, "execution")
    evidence_status = "LINKED" if valid_evidence else "INVALID" if evidence else "MISSING"
    if valid_evidence:
        verdict = "EXECUTED"
        if status != "COMPLETED" or actual == "FAIL" or "FAIL" in assertions:
            verdict = "FAILED"
        elif expected == actual and assertions and set(assertions) == {"PASS"}:
            verdict = "VERIFIED"
    return {**result, "timestamp": timestamp, "evidence": evidence, "finding_refs": finding_refs,
            "execution_status": status, "expected_result": expected, "actual_result": actual,
            "assertions": assertions, "status": verdict, "evidence_status": evidence_status}


def analyze(doc, target):
    operations = inventory(doc, target)
    endpoints = {op["endpoint_id"]: op for op in operations}
    artifacts = registry(doc)
    scenarios = [scenario(row, endpoints) for row in rows(doc, "scenarios")]
    plans = {row["scenario_id"]: row for row in scenarios}
    runs = [execution(row, endpoints, artifacts) for row in rows(doc, "executions")]
    by_id = {}
    used_evidence = {}
    for run in runs:
        key = (run["scenario_id"], run["timestamp"])
        if key in by_id and by_id[key] != run:
            raise ValueError("conflicting execution")
        by_id[key] = run
        for ref in run["evidence"]:
            artifact = artifacts.get((ref["producer"], ref["source"]))
            if (artifact is None or artifact["kind"] != "execution"
                    or ref["record_index"] >= artifact["record_count"]):
                continue
            pointer = (artifact["sha256"], ref["record_index"])
            if pointer in used_evidence and used_evidence[pointer] != key:
                raise ValueError("reused execution pointer")
            used_evidence[pointer] = key
    latest = {key[0]: by_id[key] for key in sorted(by_id)}
    coverage = []
    for endpoint in operations:
        identity = endpoint["endpoint_id"]
        current = [r for r in latest.values() if r["endpoint_id"] == identity]
        covered = {(r["location"], r["name"]) for run in current
                   if run["status"] in {"EXECUTED", "VERIFIED", "FAILED"} for r in run["parameters"]}
        coverage.append({"endpoint_id": identity, "discovery_status": "DISCOVERED",
                         "scenario_results": [{"scenario_id": key,
                                               "category": (latest.get(key) or plans[key])["category"],
                                               "authentication": (latest.get(key) or plans[key])["authentication"],
                                               "status": latest[key]["status"] if key in latest else "PLANNED"}
                                              for key in sorted(plans.keys() | latest.keys())
                                              if (latest.get(key) or plans[key])["endpoint_id"] == identity],
                         "execution_status": "NOT_TESTED" if not current else
                         next(status for status in ("FAILED", "UNKNOWN", "EXECUTED", "VERIFIED")
                              if any(run["status"] == status for run in current)),
                         "untested_parameters": [r for r in endpoint["parameters"]
                                                 if (r["location"], r["name"]) not in covered]})
    requirements = {}
    for row in rows(doc, "requirements"):
        item = scenario(row, endpoints)
        identity = item["scenario_id"]
        applicable = row.get("applicable", True)
        if type(applicable) is not bool or identity in requirements:
            raise ValueError("invalid coverage requirement")
        requirements[identity] = {**item, "status": "NOT_APPLICABLE" if not applicable else
                                  latest[identity]["status"] if identity in latest else "NOT_TESTED"}
        if not applicable:
            requirements[identity]["reason"] = p.choice(row.get("reason"),
                                                         {"unsupported", "outside-approved-scope"})
    return {"operations": operations, "scenarios": [plans[key] for key in sorted(plans)],
            "executions": [by_id[key] for key in sorted(by_id)], "coverage": coverage,
            "requirements": [requirements[key] for key in sorted(requirements)]}


def regress(doc, target):
    current = analyze(doc, target)
    baseline = p.object_value(doc.get("previous"))
    previous = analyze(baseline, target)
    current_artifacts = registry(doc)
    historical_artifacts = registry(baseline)
    current_runs = {r["scenario_id"]: r for r in current["executions"]}
    old_runs = {r["scenario_id"]: r for r in previous["executions"]}
    old_contract = {r["endpoint_id"]: (r["parameters"], r["response_contracts"])
                    for r in previous["operations"]}
    new_contract = {r["endpoint_id"]: (r["parameters"], r["response_contracts"])
                    for r in current["operations"]}
    missing = sorted(old_runs.keys() - current_runs.keys())
    regressions = sorted(key for key in old_runs.keys() & current_runs.keys()
                         if old_runs[key]["status"] == "VERIFIED"
                         and current_runs[key]["status"] != "VERIFIED")
    prior_pointers = {(artifact["sha256"], ref["record_index"])
                      for run in previous["executions"] for ref in run["evidence"]
                      if (artifact := historical_artifacts.get((ref["producer"], ref["source"])))}
    stale = []
    for key in sorted(old_runs.keys() & current_runs.keys()):
        row = current_runs[key]
        fresh_pointer = any(
            (artifact["sha256"], ref["record_index"]) not in prior_pointers
            for ref in row["evidence"]
            if (artifact := current_artifacts.get((ref["producer"], ref["source"])))
            and artifact["kind"] == "execution" and ref["record_index"] < artifact["record_count"])
        if row["timestamp"] <= old_runs[key]["timestamp"] or not fresh_pointer:
            stale.append(key)
    failures = sorted(key for key, row in current_runs.items() if row["status"] == "FAILED")
    changed = sorted(key for key in old_contract.keys() | new_contract.keys()
                     if old_contract.get(key) != new_contract.get(key))
    covered = {r["endpoint_id"] for r in current["requirements"] if r["status"] == "VERIFIED"}
    incomplete = sorted(new_contract.keys() - covered)
    old_requirements = {r["scenario_id"] for r in previous["requirements"]
                        if r["status"] != "NOT_APPLICABLE"}
    new_requirements = {r["scenario_id"] for r in current["requirements"]
                        if r["status"] != "NOT_APPLICABLE"}
    dropped = sorted(old_requirements - new_requirements)
    pending = [r for r in current["requirements"] if r["status"] not in {"VERIFIED", "NOT_APPLICABLE"}]
    conflicts = [r["endpoint_id"] for r in current["operations"] if r["conflicting_parameters"]]
    invalid = sorted(key for key, row in current_runs.items() if row["evidence_status"] == "INVALID")
    return {"complete": bool(new_contract) and not any(
                (missing, stale, regressions, failures, changed, incomplete, dropped, pending, conflicts, invalid)),
            "missing_historical_tests": missing, "stale_historical_tests": stale, "regressions": regressions,
            "unresolved_failures": failures, "changed_contracts": changed, "invalid_execution_evidence": invalid,
            "endpoints_without_verified_requirements": incomplete, "pending_requirements": pending,
            "dropped_requirements": dropped, "conflicting_endpoints": conflicts}
