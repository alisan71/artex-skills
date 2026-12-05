"""Project producer-normalized records into bounded, credential-free evidence."""
import hashlib
import json
import os
import re
import stat
import sys

MAX_BYTES = 256 * 1024
MAX_RECORDS = 256
ALIAS = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", re.ASCII)
ROUTE = re.compile(r"/(?:[A-Za-z0-9._~-]+|\{[A-Za-z_][A-Za-z0-9_]*\})?(?:/(?:[A-Za-z0-9._~-]+|\{[A-Za-z_][A-Za-z0-9_]*\}))*", re.ASCII)
METHODS = {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "TRACE", "CONNECT"}
LOCATIONS = {"query", "path", "header", "cookie"}
AUTH = {"unknown", "anonymous", "authenticated"}
LEVELS = {"none", "note", "warning", "error"}


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def reject_constant(_):
    raise ValueError("invalid JSON constant")


def parse_bytes(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("input too large")
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                         parse_constant=reject_constant)
    except RecursionError:
        raise ValueError("input nesting limit") from None
    pending = [(doc, 1)]
    while pending:
        value, depth = pending.pop()
        if depth > 32:
            raise ValueError("input nesting limit")
        if isinstance(value, dict):
            pending.extend((child, depth + 1) for child in value.values())
        elif isinstance(value, list):
            pending.extend((child, depth + 1) for child in value)
    return doc


def parse(reader):
    return parse_bytes(reader.read(MAX_BYTES + 1))


def alias(value):
    if not isinstance(value, str) or not ALIAS.fullmatch(value):
        raise ValueError("invalid alias")
    return value


def choice(value, options):
    if not isinstance(value, str) or value not in options:
        raise ValueError("invalid enum")
    return value


def route(value):
    if (not isinstance(value, str) or len(value) > 256 or not ROUTE.fullmatch(value)
            or any(part in {".", ".."} for part in value.split("/"))):
        raise ValueError("invalid reviewed route")
    return value


def array(value, limit):
    if not isinstance(value, list) or len(value) > limit:
        raise ValueError("invalid list")
    return value


def object_value(value):
    if not isinstance(value, dict):
        raise ValueError("expected object")
    return value


def stable_id(parts):
    return hashlib.sha256(json.dumps(parts, separators=(",", ":")).encode()).hexdigest()


def operation(row):
    row = object_value(row)
    method = choice(row.get("method"), METHODS)
    path = route(row.get("path"))
    scheme = choice(row.get("scheme"), {"https", "http"})
    host = alias(row.get("host")).lower()
    port = row.get("port", 443 if scheme == "https" else 80)
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("invalid port")
    base_path = route(row.get("base_path"))
    identity = [scheme, host, port, base_path, alias(row.get("tenant")),
                alias(row.get("api_version")), method, path, alias(row.get("operation"))]
    parameters = set()
    for parameter in array(row.get("parameters", []), 64):
        parameter = object_value(parameter)
        location = choice(parameter.get("location"), LOCATIONS)
        name = alias(parameter.get("name"))
        parameters.add((location, name.lower() if location == "header" else name))
    status = row.get("response_status")
    if status is not None and (type(status) is not int or not 100 <= status <= 599):
        raise ValueError("invalid status")
    return {
        "id": stable_id(identity), "scheme": scheme, "host": host, "port": port,
        "base_url": f"{scheme}://{host}:{port}{base_path}", "base_path": base_path,
        "tenant": identity[4], "api_version": identity[5], "operation": identity[8],
        "request": {"method": method, "path": path},
        "parameters": [{"location": loc, "name": name} for loc, name in sorted(parameters)],
        "authentication": choice(row.get("authentication"), AUTH),
        "response": {"status": status},
    }


def finding(row, producer):
    row = object_value(row)
    namespace = alias(row.get("namespace"))
    rule = alias(row.get("rule"))
    occurrence = alias(row.get("occurrence"))
    return {"id": stable_id([producer, namespace, rule, occurrence]),
            "producer": producer, "namespace": namespace, "rule": rule,
            "occurrence": occurrence, "level": choice(row.get("level"), LEVELS)}


def project(doc):
    doc = object_value(doc)
    records = {}
    for row in array(doc.get("records"), MAX_RECORDS):
        row = object_value(row)
        producer = alias(row.get("producer"))
        source = alias(row.get("source"))
        pointer = row.get("record_index")
        if type(pointer) is not int or not 0 <= pointer <= 1_000_000:
            raise ValueError("invalid record index")
        kind = choice(row.get("kind"), {"operation", "finding"})
        value = operation(row) if kind == "operation" else finding(row, producer)
        # Keep distinct observations for one operation or finding.
        observation = stable_id([kind, value])
        entry = records.setdefault(observation, {"kind": kind, "value": value, "evidence": set()})
        entry["evidence"].add((producer, source, pointer))
    result = []
    for _, entry in sorted(records.items()):
        entry["evidence"] = [
            {"producer": p, "source": s, "record_index": i}
            for p, s, i in sorted(entry["evidence"])
        ]
        result.append(entry)
    return {"schema_version": "1.0", "redaction": "allowlisted-metadata", "records": result}


def staged_input(basename):
    # The launcher chooses the working directory before invoking this program.
    alias(basename)
    if basename in {".", ".."}:
        raise ValueError("invalid input filename")
    with_fd = os.open(".", os.O_RDONLY | os.O_DIRECTORY)
    try:
        fd = os.open(basename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=with_fd)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_BYTES:
                raise ValueError("invalid staged input")
            with os.fdopen(fd, "rb", closefd=False) as reader:
                return parse(reader)
        finally:
            os.close(fd)
    finally:
        os.close(with_fd)


def main():
    try:
        if len(sys.argv) == 1:
            doc = parse(sys.stdin.buffer)
        elif len(sys.argv) == 3 and sys.argv[1] == "--staged":
            doc = staged_input(sys.argv[2])
        else:
            raise ValueError("invalid arguments")
        result = project(doc)
    except (OSError, ValueError, RecursionError):
        print('{"error":"invalid_evidence"}')
        return 2
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
