"""Offline Nexos Aethel report relay. Report generation only; no command execution."""
import json
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from nexus_io import atomic_json_write


SECRET_PATTERNS = [
    (
        re.compile(
            r'(?i)(authorization\s*:\s*bearer\s+)[^\s,;]+'
        ),
        r'\1[REDACTED]',
    ),
    (
        re.compile(
            r'\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|'
            r'github_pat_[A-Za-z0-9_]{20,}|'
            r'AIza[A-Za-z0-9_-]{20,}|'
            r'sk-[A-Za-z0-9_-]{16,})\b'
        ),
        '[REDACTED]',
    ),
    (
        re.compile(
            r'(?i)\b(api[_-]?key|access[_-]?token|'
            r'refresh[_-]?token|password|passwd|secret)'
            r'(\s*[=:]\s*)("[^"]*"|\'[^\']*\'|[^\s,;]+)'
        ),
        r'\1\2[REDACTED]',
    ),
]

ALLOWED_FIELDS = {
    "task_id", "command", "stdout", "stderr", "exit_code"
}


def redact(value):
    """Redact common credentials from text fields."""
    if not isinstance(value, str):
        raise ValueError("Text fields must be strings")

    result = value
    for pattern, replacement in SECRET_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def build_report(data, now=None):
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object")

    if set(data) - ALLOWED_FIELDS:
        raise ValueError("Unknown input fields")

    if not isinstance(data.get("command"), str) or not data["command"].strip():
        raise ValueError("command is required")

    exit_code = data.get("exit_code")
    if isinstance(exit_code, bool) or not isinstance(exit_code, int):
        raise ValueError("exit_code must be an integer")

    for field in ("task_id", "command", "stdout", "stderr"):
        value = data.get(field, "")
        if not isinstance(value, str):
            raise ValueError(field + " must be a string")
        if len(value) > 200_000:
            raise ValueError(field + " exceeds size limit")

    timestamp = now or datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        raise ValueError("Timestamp must include timezone")

    return {
        "schema_version": 1,
        "created_at": timestamp.astimezone(timezone.utc).isoformat(),
        "task_id": redact(data.get("task_id", "")),
        "command": redact(data["command"]),
        "stdout": redact(data.get("stdout", "")),
        "stderr": redact(data.get("stderr", "")),
        "exit_code": exit_code,
        "status": "success" if exit_code == 0 else "failed",
        "source": "termux",
        "network_used": "unknown",
    }


def write_report(data, output_dir=None, now=None):
    report = build_report(data, now=now)
    directory = Path(output_dir) if output_dir else (
        Path(__file__).resolve().parent / "reports" / "results"
    )
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    filename = f"result-{stamp}-{uuid.uuid4().hex[:8]}.json"
    target = directory / filename
    atomic_json_write(target, report)
    return target



def run_command(argv, output_dir=None, timeout=120):
    """Execution is intentionally unavailable in the report-only snapshot."""
    raise RuntimeError("BLOCKED: Result Relay is report-only; command execution is disabled")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--run":
        argv = sys.argv[2:]
        if argv and argv[0] == "--":
            argv = argv[1:]
        if not argv:
            print(
                "Usage: python result_relay.py --run -- COMMAND [ARGS...]",
                file=sys.stderr,
            )
            return 2
        try:
            path, exit_code = run_command(argv)
            print("RESULT_SAVED=" + str(path))
            print("COMMAND_EXIT_CODE=" + str(exit_code))
            return exit_code
        except (ValueError, OSError, RuntimeError) as exc:
            print("RESULT_REJECTED: " + str(exc), file=sys.stderr)
            return 4 if isinstance(exc, RuntimeError) else 2

    try:
        data = json.load(sys.stdin)
        path = write_report(data)
        print("RESULT_SAVED=" + str(path))
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print("RESULT_REJECTED: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
