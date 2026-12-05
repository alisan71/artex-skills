"""Saved response controls and finding/coverage evidence adapters."""
import re

import project as p
from api_coverage import analyze, digest, linked, registry
from api_inventory import references, rows

CONTROLS = {
    "content-security-policy", "content-security-policy-report-only", "x-frame-options",
    "x-content-type-options", "strict-transport-security", "referrer-policy",
    "permissions-policy", "cross-origin-opener-policy", "cross-origin-resource-policy",
    "cross-origin-embedder-policy",
}


def browser(doc, _target):
    results = []
    for response in rows(doc, "responses"):
        values = {name: [] for name in CONTROLS}
        for header in rows(response, "headers", 128):
            name = header.get("name")
            value = header.get("value")
            if isinstance(name, str) and name.lower() in values and isinstance(value, str):
                values[name.lower()].append(value.strip())
        review = {}
        for name, entries in sorted(values.items()):
            review[name] = {"count": len(entries),
                            "status": "MISSING" if not entries else "SINGLE" if len(entries) == 1
                            else "DUPLICATED" if len(set(entries)) == 1 else "MULTIPLE_VALUES"}
        csp = values["content-security-policy"]
        frame = [part.split() for policy in csp for part in policy.split(";")
                 if re.match(r"^\s*frame-ancestors(?:\s|$)", part, re.I)]
        kinds = {"deny" if directive[1:] == ["'none'"] else
                 "sameorigin" if directive[1:] == ["'self'"] else "other" for directive in frame}
        xfo = {entry.lower() for entry in values["x-frame-options"]}
        results.append({"evidence": references(response), "headers": review,
                        "csp_frame_ancestors_present": bool(frame),
                        "framing_conflict": bool(kinds and xfo and kinds != xfo),
                        "xfo_recognized": bool(xfo) and xfo <= {"deny", "sameorigin"},
                        "nosniff": [v.lower() for v in values["x-content-type-options"]] == ["nosniff"]})
    return {"responses": sorted(results, key=p.stable_id)}


def sarif(doc, _target):
    findings = {}
    for artifact in rows(doc, "sarif", 16):
        producer = p.alias(artifact.get("producer"))
        source = p.alias(artifact.get("source"))
        approved = p.object_value(artifact.get("locations", {}))
        index = 0
        for run in rows(p.object_value(artifact.get("document")), "runs", 32):
            driver = p.object_value(p.object_value(run.get("tool")).get("driver"))
            tool = p.alias(driver.get("name"))
            for result in rows(run, "results"):
                rule = p.alias(result.get("ruleId"))
                level = p.choice(result.get("level", "warning"), p.LEVELS)
                locations = []
                unreviewed = False
                for loc in rows(result, "locations", 16):
                    physical = p.object_value(loc.get("physicalLocation", {}))
                    uri = p.object_value(physical.get("artifactLocation", {})).get("uri")
                    if not isinstance(uri, str) or uri not in approved:
                        unreviewed = True
                        continue
                    region = p.object_value(physical.get("region", {}))
                    span = [region.get(key) for key in ("startLine", "startColumn", "endLine", "endColumn")]
                    if any(n is not None and (type(n) is not int or not 1 <= n <= 1_000_000)
                           for n in span):
                        raise ValueError("invalid SARIF region")
                    locations.append([p.alias(approved[uri]), *span])
                locations.sort(key=p.stable_id)
                ref = {"producer": producer, "source": source, "record_index": index}
                index += 1
                fingerprints = p.object_value(result.get("fingerprints", {}))
                occurrence = fingerprints.get("artExReviewedId")
                if occurrence is not None:
                    occurrence = digest(occurrence)
                identity = p.stable_id([producer, tool, rule, level, locations,
                                        occurrence if occurrence and not unreviewed else ref])
                finding = findings.setdefault(identity, {"finding_id": identity, "producer": producer,
                                                          "tool": tool, "rule": rule, "level": level,
                                                          "locations": locations, "evidence": []})
                if ref not in finding["evidence"]:
                    finding["evidence"].append(ref)
    for finding in findings.values():
        finding["evidence"].sort(key=p.stable_id)
    return {"findings": [findings[key] for key in sorted(findings)]}


def findings(doc, _target):
    artifacts = registry(doc)
    results = {}
    for row in rows(doc, "findings"):
        identity = digest(row.get("finding_id"))
        refs = references(row)
        severity = p.choice(row.get("severity"), {"critical", "high", "medium", "low", "info"})
        confidence = p.choice(row.get("confidence"), {"high", "medium", "low", "unknown"})
        status = p.choice(row.get("status"), {"CONFIRMED", "UNVERIFIED"})
        verified = linked(refs, artifacts, "execution") and row.get("reproduction_assertion") == "PASS"
        if status == "CONFIRMED" and (not verified or confidence in {"low", "unknown"}):
            raise ValueError("unsupported confirmation")
        if identity in results:
            raise ValueError("duplicate finding")
        results[identity] = {"finding_id": identity, "severity": severity, "confidence": confidence,
                             "status": status, "evidence": refs}
    return {"findings": [results[key] for key in sorted(results)]}


def validate_coverage(doc, target):
    result = analyze(doc, target)
    actual = {r["endpoint_id"]: r for r in result["coverage"]}
    claims = {}
    for row in rows(doc, "claims"):
        endpoint = digest(row.get("endpoint_id"))
        if endpoint in claims:
            raise ValueError("duplicate coverage claim")
        claims[endpoint] = p.choice(row.get("execution_status"),
                                    {"NOT_TESTED", "UNKNOWN", "EXECUTED", "VERIFIED", "FAILED"})
    missing = sorted(actual.keys() - claims.keys())
    inconsistent = sorted(key for key, status in claims.items()
                          if key not in actual or actual[key]["execution_status"] != status)
    return {**result, "valid": not missing and not inconsistent, "missing_claims": missing,
            "inconsistent_claims": inconsistent}
