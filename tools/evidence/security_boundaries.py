"""Independent fixture controls for candidate scanner and SBOM integrations."""
import json
import os
import stat

import project


def read_private_file(root_fd, basename):
    """Read one regular file relative to a directory descriptor owned by the caller."""
    project.alias(basename)
    fd = os.open(basename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root_fd)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > project.MAX_BYTES:
            raise ValueError("invalid input file")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            payload = stream.read(project.MAX_BYTES + 1)
        if len(payload) > project.MAX_BYTES:
            raise ValueError("input too large")
        return payload
    finally:
        os.close(fd)


def sbom_document(payload, max_depth=32):
    if len(payload) > project.MAX_BYTES:
        raise ValueError("input too large")
    try:
        document = json.loads(payload.decode("utf-8"), object_pairs_hook=project.unique_object)
    except (ValueError, RecursionError):
        raise ValueError("invalid SBOM") from None
    project.object_value(document)
    pending = [(document, 1)]
    while pending:
        value, depth = pending.pop()
        if depth > max_depth:
            raise ValueError("SBOM nesting limit")
        children = value.values() if isinstance(value, dict) else value
        if isinstance(value, (dict, list)):
            pending.extend((child, depth + 1) for child in children)
    return document


def scanner_record(rule, level, file_index, line):
    # The trusted caller supplies a catalog rule and opaque file index.
    if not isinstance(rule, str) or rule not in {"fixture-secret-rule"}:
        raise ValueError("unknown scanner rule")
    if not isinstance(level, str) or level not in {"critical", "high", "medium", "low"}:
        raise ValueError("unknown severity")
    if type(file_index) is not int or file_index < 0 or type(line) is not int or line < 1:
        raise ValueError("invalid location")
    return {"rule": rule, "level": level, "file_index": file_index, "line": line}
