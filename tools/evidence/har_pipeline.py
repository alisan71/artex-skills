"""Offline HAR projection for the disposable synthetic integration fixture."""
import ctypes
import errno
import hashlib
import json
import pathlib
import resource
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project

HAR_COMMIT = "29ffe0d2e26dc97b2adaa329328beb228ba8c356"
FIXTURE_ORIGIN = ("https", "api.example.invalid", 443)
FIXTURE_ROUTE = "/v1/widgets"


def restrict_process():
    library = ctypes.CDLL("libseccomp.so.2")
    library.seccomp_init.argtypes = [ctypes.c_uint32]
    library.seccomp_init.restype = ctypes.c_void_p
    library.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    library.seccomp_rule_add.argtypes = [
        ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint,
    ]
    library.seccomp_load.argtypes = [ctypes.c_void_p]
    library.seccomp_release.argtypes = [ctypes.c_void_p]
    ctx = library.seccomp_init(0x7fff0000)
    if not ctx:
        raise RuntimeError("process restriction failed")
    try:
        for name in (b"socket", b"socketpair", b"connect", b"execve", b"execveat",
                     b"clone", b"clone3", b"fork", b"vfork"):
            syscall = library.seccomp_syscall_resolve_name(name)
            if syscall < 0 or library.seccomp_rule_add(ctx, 0x50000 | errno.EPERM, syscall, 0):
                raise RuntimeError("process restriction failed")
        if library.seccomp_load(ctx):
            raise RuntimeError("process restriction failed")
    finally:
        library.seccomp_release(ctx)
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024**2,) * 2)
    resource.setrlimit(resource.RLIMIT_CPU, (4, 4))


def verified_sources(root):
    manifest = pathlib.Path(__file__).resolve().parents[2] / "evidence/SOURCE-MANIFEST.json"
    rows = json.loads(manifest.read_bytes())
    package = root / "haralyzer"
    expected = {
        pathlib.PurePosixPath(row["path"]).name: row["sha256"]
        for row in rows if row["repository"] == "haralyzer/haralyzer"
        and row["commit"] == HAR_COMMIT and row["path"].startswith("haralyzer/")
    }
    if not expected or package.is_symlink() or {p.name for p in package.iterdir()} != expected.keys():
        raise ValueError("unexpected source files")
    for name, digest in expected.items():
        path = package / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > project.MAX_BYTES:
            raise ValueError("unexpected source file")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("source hash mismatch")


def normalize(doc, parser, entry):
    parsed = parser(doc)
    records = []
    for index, raw in enumerate(project.array(parsed.har_data["entries"], project.MAX_RECORDS)):
        item = entry(project.object_value(raw))
        uri = urlsplit(item.request.url)
        port = uri.port if uri.port is not None else 443
        if ((uri.scheme, uri.hostname, port) != FIXTURE_ORIGIN or uri.path != FIXTURE_ROUTE
                or uri.username is not None or uri.password is not None
                or item.request["method"] != "GET"):
            raise ValueError("outside reviewed fixture mapping")
        records.append({
            "kind": "operation", "producer": "haralyzer", "source": "synthetic-har",
            "record_index": index, "method": "GET", "scheme": "https",
            "host": FIXTURE_ORIGIN[1], "base_path": "/v1", "path": "/widgets",
            "tenant": "synthetic", "api_version": "v1", "operation": "widgets",
            "authentication": "unknown",
            "response_status": item.response["status"],
        })
    return project.project({"records": records})


def main():
    try:
        if len(sys.argv) != 4:
            raise ValueError("invalid arguments")
        source, dependencies = map(pathlib.Path, sys.argv[1:3])
        verified_sources(source)
        restrict_process()
        sys.path[:0] = [str(source), str(dependencies)]
        from haralyzer import HarParser, HarEntry
        import dateutil
        import six
        if (dateutil.__version__, six.__version__) != ("2.9.0.post0", "1.17.0"):
            raise ValueError("unexpected dependency version")
        doc = project.staged_input(sys.argv[3])
        result = normalize(doc, HarParser, HarEntry)
        print(json.dumps(result, sort_keys=True, separators=(",", ":")))
        return 0
    except Exception:
        print('{"error":"invalid_har_evidence"}')
        return 2


if __name__ == "__main__":
    sys.exit(main())
