"""Bounded entry point for offline API testing evidence skills."""
import json
import pathlib
import signal
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project as p
from api_coverage import analyze, regress
from api_inventory import har
from api_quality import authorization, generate, workflow
from api_review import browser, findings, sarif, validate_coverage
from har_pipeline import restrict_process

SKILLS = {
    "api-coverage-analyzer": analyze,
    "api-test-case-generator": generate,
    "api-authorization-auditor": authorization,
    "stateful-api-workflow-tester": workflow,
    "api-regression-completion-auditor": regress,
    "haralyzer": har,
    "authorization-matrix": authorization,
    "browser-controls": browser,
    "sarif-helpers": sarif,
    "findings-validator": findings,
    "coverage-validator": validate_coverage,
}


def timeout(_signum, _frame):
    raise TimeoutError


def main():
    try:
        skill = p.choice(sys.argv[1] if len(sys.argv) > 1 else None, SKILLS)
        signal.signal(signal.SIGALRM, timeout)
        signal.alarm(5)
        restrict_process()
        if len(sys.argv) == 2:
            doc = p.parse(sys.stdin.buffer)
        elif len(sys.argv) == 4 and sys.argv[2] == "--staged":
            doc = p.staged_input(sys.argv[3])
        else:
            raise ValueError("invalid invocation")
        doc = p.object_value(doc)
        p.choice(doc.get("schema_version"), {"api-testing/1.0"})
        p.choice(doc.get("redaction"), {"allowlisted-metadata", "private-har"} if skill == "haralyzer"
                 else {"allowlisted-metadata"})
        assessment = p.alias(doc.get("assessment_id"))
        target = p.alias(doc.get("target"))
        result = SKILLS[skill](doc, target)
        output = json.dumps({**result, "skill": skill, "schema_version": "api-testing/1.0",
                             "assessment_id": assessment, "target": target,
                             "redaction": "allowlisted-metadata"}, sort_keys=True,
                            separators=(",", ":"), allow_nan=False)
        if len(output) > p.MAX_BYTES:
            raise ValueError("output limit")
        print(output)
        return 0
    except TimeoutError:
        print('{"error":"time_limit"}')
        return 3
    except (OSError, ValueError, TypeError, RecursionError, UnicodeError, MemoryError):
        print('{"error":"invalid_api_evidence"}')
        return 2
    except RuntimeError:
        print('{"error":"execution_boundary_unavailable"}')
        return 3
    finally:
        signal.alarm(0)


if __name__ == "__main__":
    sys.exit(main())
