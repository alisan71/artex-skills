"""Offline scenario definitions and evidence comparators."""
import project as p
from api_coverage import context, linked, registry, scenario, scope
from api_inventory import inventory, references, rows


def generate(doc, target):
    auth = context(doc.get("authentication"))
    operations = {op["endpoint_id"]: op for op in inventory(doc, target)}
    plans = []
    acceptable = {"valid", "response-schema", "pagination", "filtering", "idempotency"}
    samples = {"string": "synthetic", "integer": 1, "number": 1.5, "boolean": True,
               "array": [], "object": {}, "null": None}

    def add(endpoint, category, params, value, assertion):
        identity = scenario({"endpoint_id": endpoint["endpoint_id"], "category": category,
                             "authentication": auth, "parameters": params}, operations)
        plans.append({**identity, "status": "PLANNED",
                      "preconditions": ["explicit-isolated-target", "synthetic-fixtures"],
                      "synthetic_input": value, "expected_behavior": "success" if category in
                      acceptable else "documented-input-policy", "assertions": [assertion],
                      "risk": "read-only-operation" if endpoint["method"] in {"GET", "HEAD", "OPTIONS"}
                      else "potential-state-change"})

    for row in rows(doc, "constraints"):
        item = scope({**row, "category": "boundary", "authentication": auth}, operations)
        endpoint = operations[item["endpoint_id"]]
        params = item["parameters"]
        if len(params) != 1:
            raise ValueError("one constrained parameter required")
        limits = {name: row[name] for name in ("minimum", "maximum") if name in row}
        if any(type(value) is not int or abs(value) > 10**9 for value in limits.values()):
            raise ValueError("invalid integer bound")
        if limits and limits.get("minimum", -10**9) > limits.get("maximum", 10**9):
            raise ValueError("inverted bounds")
        if limits:
            candidates = {}
            if "minimum" in limits:
                candidates.update(minimum=limits["minimum"], below_minimum=limits["minimum"] - 1)
            if "maximum" in limits:
                candidates.update(maximum=limits["maximum"], above_maximum=limits["maximum"] + 1)
            add(endpoint, "boundary", params, candidates, "documented-integer-boundaries")
        if "enum" in row:
            allowed = p.array(row["enum"], 64)
            if not allowed or any(not isinstance(value, str) or len(value) > 256 for value in allowed):
                raise ValueError("invalid string enum")
            candidate = next(f"synthetic-out-of-enum-{i}" for i in range(len(allowed) + 1)
                             if f"synthetic-out-of-enum-{i}" not in allowed)
            add(endpoint, "invalid-enum", params, {"value": candidate}, "documented-enum-policy")

    for op in operations.values():
        params = op["parameters"]
        baseline = [{"location": r["location"], "name": r["name"], "value": samples[r["type"]]}
                    for r in params if r["type"] in samples and r["location"] in {"query", "path", "body"}]
        add(op, "valid", baseline, baseline, "documented-success-status")
        add(op, "response-schema", [], baseline, "matches-reviewed-response-schema")
        add(op, "error-handling", [], [], "matches-documented-error-contract")
        body = [r for r in params if r["location"] == "body"]
        if body:
            add(op, "content-type", [], {"content_type": "application/x-synthetic"},
                "documented-content-type-policy")
            add(op, "additional-property", [], {"extra_property": "syntheticExtra"},
                "documented-additional-property-policy")
        for param in params:
            if param["location"] not in {"query", "path", "body"}:
                continue
            if param["required"] and param["location"] != "path":
                add(op, "missing-required", [param], {"omit": True}, "documented-required-field-policy")
            if param["type"] and param["location"] == "body":
                value = False if param["type"] != "boolean" else {"synthetic": True}
                add(op, "invalid-type", [param], {"value": value}, "documented-type-policy")
                add(op, "null", [param], {"value": None}, "documented-null-policy")
            if param["type"] == "string" and param["location"] != "path":
                add(op, "empty", [param], {"value": ""}, "documented-empty-value-policy")
            if param["location"] == "query" and param["name"] in {"page", "limit", "offset"}:
                add(op, "pagination", [param], {"value": 1}, "documented-page-boundaries")
            if param["location"] == "query" and param["name"] == "filter":
                add(op, "filtering", [param], {"value": "synthetic"}, "documented-filter-semantics")
        if op["method"] in {"GET", "HEAD", "PUT", "DELETE", "OPTIONS"}:
            add(op, "idempotency", [], {"repetitions": 2}, "same-intended-resource-state")
    by_id = {}
    for plan in plans:
        key = plan["scenario_id"]
        if key in by_id and by_id[key] != plan:
            raise ValueError("conflicting scenario constraints")
        by_id[key] = plan
    return {"scenarios": [by_id[key] for key in sorted(by_id)]}


def authorization(doc, target):
    endpoints = {op["endpoint_id"]: op for op in inventory(doc, target)}
    artifacts = registry(doc)
    results = {}
    for row in rows(doc, "checks"):
        review = scope({**row, "category": "authorization"}, endpoints)
        owner = p.alias(row.get("resource_owner"))
        resource = p.alias(row.get("resource"))
        tenant = p.alias(row.get("resource_tenant"))
        expected = p.choice(row.get("expected_access"), {"ALLOW", "DENY"})
        observed = p.choice(row.get("observed_access", "UNKNOWN"), {"ALLOW", "DENY", "UNKNOWN"})
        data = p.choice(row.get("data_check", "UNKNOWN"), {"PASS", "FAIL", "UNKNOWN"})
        effects = p.choice(row.get("side_effect_check", "UNKNOWN"), {"PASS", "FAIL", "UNKNOWN"})
        refs = references(row)
        status = row.get("http_status")
        if status is not None and (type(status) is not int or not 100 <= status <= 599):
            raise ValueError("invalid HTTP status")
        if not refs and observed == "UNKNOWN" and status is None:
            verdict = "NOT_TESTED"
        elif not linked(refs, artifacts, "execution") or status is None:
            verdict = "UNKNOWN"
        elif "FAIL" in {data, effects} or observed not in {expected, "UNKNOWN"}:
            verdict = "FAIL"
        elif observed == expected and data == effects == "PASS":
            verdict = "PASS"
        else:
            verdict = "UNKNOWN"
        key = p.stable_id([review, owner, resource, tenant])
        result = {**review, "check_id": key, "resource_owner": owner, "resource": resource,
                  "resource_tenant": tenant, "expected_access": expected, "observed_access": observed,
                  "http_status": status, "evidence": refs, "verdict": verdict,
                  "data_check": data, "side_effect_check": effects}
        if key in results and results[key] != result:
            raise ValueError("conflicting authorization observations")
        results[key] = result
    return {"results": [results[key] for key in sorted(results)]}


def workflow(doc, target):
    """Check a dependency graph and compare saved synthetic state transitions."""
    endpoints = {op["endpoint_id"]: op for op in inventory(doc, target)}
    artifacts = registry(doc)
    steps = {}
    for row in rows(doc, "steps", 64):
        item = scope({**row, "category": "workflow"}, endpoints)
        name = p.alias(row.get("step"))
        if name in steps:
            raise ValueError("duplicate workflow step")
        steps[name] = {**item, "step": name,
                       "depends_on": sorted({p.alias(d) for d in p.array(row.get("depends_on", []), 64)}),
                       "from": p.alias(row.get("from")), "to": p.alias(row.get("to")),
                       "cleanup": p.choice(row.get("purpose", "test"), {"test", "cleanup"}) == "cleanup"}
    graph = []
    completed = set()
    while len(completed) < len(steps):
        ready = sorted(name for name, item in steps.items()
                       if name not in completed and set(item["depends_on"]) <= completed)
        if not ready:
            raise ValueError("unresolved workflow dependencies")
        graph.extend(steps[name] for name in ready)
        completed.update(ready)
    initial = p.alias(doc.get("initial_state"))
    state = initial
    completed.clear()
    results = []
    for row in rows(doc, "observations", 128):
        name = p.alias(row.get("step"))
        if name not in steps:
            raise ValueError("unknown workflow step")
        item = steps[name]
        before, after = p.alias(row.get("before")), p.alias(row.get("after"))
        refs = references(row)
        if not linked(refs, artifacts, "execution"):
            status = "UNKNOWN"
        elif (name in completed or not set(item["depends_on"]) <= completed or
              before != state or before != item["from"] or after != item["to"]):
            status = "FAILED"
            state = after
        else:
            status = "VERIFIED"
            completed.add(name)
            state = after
        results.append({"step": name, "before": before, "after": after,
                        "status": status, "evidence": refs})
    cleanup = ("VERIFIED" if results and results[-1]["status"] == "VERIFIED"
               and steps[results[-1]["step"]]["cleanup"] and state == initial else "UNKNOWN")
    return {"graph": graph, "results": results, "cleanup": cleanup,
            "untested_steps": sorted(steps.keys() - completed)}
