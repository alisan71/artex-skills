"""Bounded subprocess collection for trusted commands in the local fixture harness."""
import json
import os
import pathlib
import selectors
import signal
import subprocess
import time


class Rejected(RuntimeError):
    """Carries a fixed status code and no child output."""


def collect(argv, cwd, timeout=5, stream_limit=256 * 1024):
    deadline = time.monotonic() + timeout
    try:
        process = subprocess.Popen(
            argv, cwd=cwd, env={}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, start_new_session=True,
        )
    except OSError:
        raise Rejected("launch_failed") from None
    stdout = bytearray()
    sizes = {"stdout": 0, "stderr": 0}
    try:
        with selectors.DefaultSelector() as watched:
            for name in sizes:
                watched.register(getattr(process, name), selectors.EVENT_READ, name)
            while watched.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise Rejected("timed_out")
                ready = watched.select(remaining)
                if not ready:
                    raise Rejected("timed_out")
                for key, _ in ready:
                    chunk = os.read(key.fd, 8192)
                    if not chunk:
                        watched.unregister(key.fileobj)
                        continue
                    sizes[key.data] += len(chunk)
                    if sizes[key.data] > stream_limit:
                        raise Rejected("output_limit")
                    if key.data == "stdout":
                        stdout.extend(chunk)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise Rejected("timed_out")
        try:
            code = process.wait(timeout=remaining)
        except subprocess.TimeoutExpired:
            raise Rejected("timed_out") from None
        if code != 0:
            raise Rejected("worker_failed")
        if sizes["stderr"]:
            raise Rejected("unexpected_stderr")
        try:
            payload = json.loads(stdout)
        except (ValueError, RecursionError):
            raise Rejected("incomplete_output") from None
        if (not isinstance(payload, dict) or payload.get("schema_version") != "1.0"
                or payload.get("redaction") != "allowlisted-metadata"
                or not isinstance(payload.get("records"), list)):
            raise Rejected("unexpected_output")
        return bytes(stdout)
    finally:
        if process.returncode is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        process.wait()
        process.stdout.close()
        process.stderr.close()


def publish_fixture(argv, stage, timeout=5):
    """Publish only complete output inside a caller-owned disposable directory."""
    result = collect(argv, stage, timeout=timeout)
    artifact = pathlib.Path(stage) / "inventory.json"
    with artifact.open("xb") as output:
        output.write(result)
    return artifact
