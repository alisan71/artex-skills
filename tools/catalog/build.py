"""Build the unified catalog from reviewed repository records and local packages.

This is an offline inventory compiler. It does not import candidate code,
execute Skill commands, or grant access to any runtime service.
"""
import argparse
import hashlib
from collections import Counter, defaultdict
import json
import shutil
from pathlib import Path

RUNTIME_FILES = (
    "api_testing.py", "api_inventory.py", "api_coverage.py", "api_quality.py",
    "api_review.py", "project.py", "har_pipeline.py",
)

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL_CHECKPOINT = "ce0f722ee644ad903c5be6e71fbf363e9e7eaec4"

LOCAL = {
    "api-authorization-auditor": "api-security",
    "api-coverage-analyzer": "evidence-reporting",
    "api-regression-completion-auditor": "security-testing",
    "api-test-case-generator": "security-testing",
    "stateful-api-workflow-tester": "orchestration",
}

MODES = {
    "authorization-matrix": ("api-security", "authorization-matrix"),
    "browser-controls": ("web-security", "browser-controls"),
    "cloudflare-coverage-validator": ("evidence-reporting", "coverage-validator"),
    "cloudflare-findings-validator": ("evidence-reporting", "findings-validator"),
    "haralyzer": ("reconnaissance", "haralyzer"),
    "sarif-helpers": ("evidence-reporting", "sarif-helpers"),
}

OTHER_DOMAINS = {
    "artex-pro-markdown-fences": "evidence-reporting",
    "codeql-db-quality": "source-code-security",
    "framework-patch-review": "source-code-security",
    "manifest-dependency-auditor": "source-code-security",
    "oasdiff-flatten": "api-security",
    "postman-collection": "reconnaissance",
    "redocly-stats": "api-security",
    "report-regressions": "security-testing",
    "runtime-patch-review": "source-code-security",
    "sarif-object-model": "evidence-reporting",
    "sbom-check": "source-code-security",
    "secret-scanner": "source-code-security",
    "semgrep-sarif-merge": "evidence-reporting",
}

HISTORICAL = {
    "api-recon": "reconnaissance",
    "api-security": "api-security",
    "bbot-recon": "reconnaissance",
    "codeaudit": "source-code-security",
    "edr-bypass": "security-testing",
    "patch-diff": "source-code-security",
    "php2shell": "security-testing",
    "playwright-cli": "web-security",
    "rea": "reconnaissance",
    "scopesentry": "reconnaissance",
    "third-party-code-review": "source-code-security",
}


def read(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def unique(rows, key):
    index = {}
    for row in rows:
        identity = row[key]
        if identity in index:
            raise ValueError(f"duplicate inventory key: {identity}")
        index[identity] = row
    return index


def skill_metadata(path):
    text = path.read_text(encoding="utf-8")
    fields = {}
    if not text.startswith("---\n"):
        raise ValueError(f"missing front matter: {path.name}")
    front, separator, body = text[4:].partition("\n---\n")
    if not separator or not body.strip():
        raise ValueError(f"incomplete Skill document: {path.name}")
    for line in front.splitlines():
        key, separator, value = line.partition(":")
        if not separator or key in fields or key not in {"name", "description", "compatibility"}:
            raise ValueError(f"invalid or duplicate metadata: {path.name}")
        fields[key] = value.strip()
    if set(fields) != {"name", "description", "compatibility"} or not all(fields.values()):
        raise ValueError(f"missing required metadata: {path.name}")
    if fields["name"] != path.parent.name:
        raise ValueError(f"Skill name mismatch: {path.parent.name}")
    return fields


def catalog(root=ROOT):
    before = read(root, "inventory/repositories.json")
    observations = read(root, "inventory/remote-head-observations.json")
    remote = unique(observations["records"], "seed")
    repositories = unique(before, "seed")
    trees = unique(read(root, "inventory/pinned-tree-paths.json")["records"], "seed")
    if trees.keys() != repositories.keys():
        raise ValueError("repository and tree observation sets differ")
    if remote.keys() != repositories.keys():
        raise ValueError("repository and remote observation sets differ")
    original = read(root, "inventory/original-repository-seeds.json")
    if original["checkpoint"] != ORIGINAL_CHECKPOINT or len(original["seeds"]) != 44:
        raise ValueError("original cohort checkpoint mismatch")
    original_seeds = set(original["seeds"])
    if len(original_seeds) != 44 or original_seeds - repositories.keys():
        raise ValueError("original cohort differs from inventory")

    compatibility = unique(read(root, "compatibility/compatibility-matrix.json"), "id")
    dependencies = unique(read(root, "inventory/dependencies.json"), "component")
    licenses = unique(read(root, "audits/licensing/component-decisions.json"), "id")
    reviewed = unique(read(root, "inventory/skills.json"), "id")
    if reviewed.keys() != (MODES.keys() | OTHER_DOMAINS.keys()) or reviewed.keys() != compatibility.keys():
        raise ValueError("reviewed inventory, domains and compatibility disagree")
    by_repository = defaultdict(list)
    for entry in read(root, "evidence/SOURCE-MANIFEST.json") + read(root, "evidence/PHASE8-SOURCE-MANIFEST.json"):
        by_repository[entry["repository"]].append(entry)
    skills = []
    for identity, row in reviewed.items():
        domain, adapter = MODES.get(identity, (OTHER_DOMAINS.get(identity), None))
        kind = ("instructions" if row["prompt_only"] else "library" if
                identity in {"haralyzer", "postman-collection", "sarif-helpers", "sarif-object-model"}
                else "external-executable")
        if identity == "artex-pro-markdown-fences":
            kind = "licensed-local-extraction"
        skills.append({"id": identity, "domain": domain, "kind": kind, "local_adapter": adapter,
                       "source_review": row, "compatibility": compatibility[identity],
                       "dependency_review": dependencies.get(identity), "license_decision": licenses.get(identity)})
    manifests = {path.parent.name: path for path in (root / "skills").glob("*/SKILL.md")}
    if manifests.keys() != LOCAL.keys():
        raise ValueError("local Skill manifests differ from the approved native profile")
    for identity, path in sorted(manifests.items()):
        metadata = skill_metadata(path)
        argv = ["python3", "-IBS", "/fixture/tools/evidence/api_testing.py", identity,
                "--staged", "input.json"]
        if " ".join(argv) not in path.read_text(encoding="utf-8"):
            raise ValueError(f"documented command drift: {identity}")
        skills.append({"id": identity, "domain": LOCAL[identity], "kind": "local-executable",
                       "manifest": path.relative_to(root).as_posix(), "metadata": metadata,
                       "runtime": {"argv": argv, "schema": "api-testing/1.0", "target_network": "none",
                                   "native_fixture": "tests/bridge/api_evidence_acceptance_test.go"}})
    repo_rows = []
    for seed, row in repositories.items():
        cohort = ("initial" if row["group"] != "discovery" else
                  "follow-up" if seed in original_seeds else "later-dependency")
        tree = trees[seed]
        if tree["commit"] != row["pinned_commit"]:
            raise ValueError(f"tree pin mismatch: {seed}")
        refs = {entry["url"]: entry for entry in by_repository[row["repository"]]}
        path_counts = {key: len(value) for key, value in tree.items() if isinstance(value, list)}
        repo_rows.append({**row, "cohort": cohort, "remote_head": remote[seed],
                          "pinned_tree": {"status": tree["status"], "path_counts": path_counts,
                                          "index": "inventory/pinned-tree-paths.json"},
                          "reviewed_components": sorted(s["id"] for s in reviewed.values()
                                                        if s["repository"] == row["repository"]),
                          "reviewed_source_records": [refs[key] for key in sorted(refs)]})
    if Counter(r["cohort"] for r in repo_rows) != {"initial": 35, "follow-up": 9, "later-dependency": 3}:
        raise ValueError("repository cohort counts disagree")
    bundle_files = [f"tools/evidence/{name}" for name in RUNTIME_FILES]
    bundle_files.extend(path.relative_to(root).as_posix() for path in manifests.values())
    bundle_files.append("evidence/API-TESTING.md")
    bundle = [{"path": name, "sha256": hashlib.sha256((root / name).read_bytes()).hexdigest()}
              for name in sorted(bundle_files)]
    return {"schema_version": "artex-skills-catalog/1.0",
            "local_bundle": {"files": bundle, "dependencies": ["Linux", "Python 3", "libseccomp.so.2"],
                             "worker_image": "tests/bridge/Dockerfile.api-fixture"},
            "remote_observed_at": observations["observed_at"],
            "repositories": repo_rows, "skills": sorted(skills, key=lambda skill: skill["id"]),
            "historical_references": [{"id": name, "domain_hint": domain, "status": "UNVERIFIED_SOURCE"}
                                      for name, domain in sorted(HISTORICAL.items())]}


def stage_bundle(destination, bundle):
    # The catalog is reconstructed from fixed trusted paths. Read and verify
    # every byte before creating the destination, then use exclusive writes.
    payloads = {}
    for entry in bundle["files"]:
        name = entry["path"]
        raw = (ROOT / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError(f"bundle payload changed: {name}")
        payloads[name] = raw
    destination.mkdir(mode=0o700)
    try:
        for name, raw in payloads.items():
            output = destination / name
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("xb") as stream:
                stream.write(raw)
    except OSError:
        shutil.rmtree(destination)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="compare with the committed catalog")
    action.add_argument("--stage-bundle", type=Path, help="copy the verified local bundle to a new directory")
    args = parser.parse_args()
    document = catalog()
    rendered = json.dumps(document, indent=2, sort_keys=True) + "\n"
    if args.check or args.stage_bundle is not None:
        path = ROOT / "inventory/unified-catalog.json"
        if path.read_text(encoding="utf-8") != rendered:
            parser.exit(1, "unified catalog is stale\n")
        if args.stage_bundle is not None:
            try:
                stage_bundle(args.stage_bundle, document["local_bundle"])
            except (OSError, ValueError) as error:
                parser.exit(2, f"bundle staging failed: {error}\n")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
