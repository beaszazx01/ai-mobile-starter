#!/usr/bin/env python3
"""Read-only task status summary. Never executes or modifies tasks."""
import json
import os
import re
import stat
from datetime import datetime, timezone
from pathlib import Path

from nexus_io import MAX_JSON_BYTES, _open_directory

BASE = Path(__file__).resolve().parent
OUTBOX = BASE / "dispatcher" / "outbox"
PROCESSED = BASE / "dispatcher" / "processed"
REJECTED = BASE / "dispatcher" / "rejected"
REPORTS = BASE / "reports" / "results"
MAX_ITEMS = 100

SOURCES = (
    ("queued", OUTBOX),
    ("processed", PROCESSED),
    ("rejected", REJECTED),
    ("reports", REPORTS),
)

REQUEST_VERSION = "nexos.task.v1"
REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
REPORT_NAME_RE = re.compile(
    r"^result-\d{8}T\d{6}-[a-f0-9]{8}$"
)
TASK_TYPES = {
    "analysis", "bugfix", "feature",
    "documentation", "research", "maintenance",
}
DENY_PARTS = {
    ".git", ".env", "secrets",
    "credentials", "node_modules", "__pycache__",
}
REQUEST_FIELDS = {
    "contract_version", "request_id", "title", "task",
    "task_type", "acceptance_criteria", "constraints",
    "allowed_paths", "requested_by", "created_at", "status",
    "approval_required", "execution_enabled",
    "publishing_enabled", "permitted_cost",
}
REPORT_FIELDS = {
    "schema_version", "created_at", "task_id", "command",
    "stdout", "stderr", "exit_code", "status",
    "source", "network_used",
}


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _timestamp_is_aware(value):
    if not isinstance(value, str) or len(value) > 64:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except (ValueError, TypeError):
        return False


def _read_json_entry(directory_fd, name):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(name, flags, dir_fd=directory_fd)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("JSON entry is not a regular file")

        chunks = bytearray()
        while True:
            remaining = MAX_JSON_BYTES + 1 - len(chunks)
            block = os.read(fd, min(65536, remaining))
            if not block:
                break
            chunks.extend(block)
            if len(chunks) > MAX_JSON_BYTES:
                raise ValueError("JSON file exceeds maximum size")

        return json.loads(
            chunks.decode("utf-8"),
            object_pairs_hook=_unique_object,
        )
    finally:
        os.close(fd)


def _validate_string_list(value, field):
    if not isinstance(value, list) or len(value) > 20:
        raise ValueError(f"invalid {field}")

    for item in value:
        if (
            not isinstance(item, str)
            or not item.strip()
            or len(item) > 500
        ):
            raise ValueError(f"invalid {field} item")


def _validate_request(data, filename_id, category):
    if set(data) != REQUEST_FIELDS:
        raise ValueError("request fields do not match Dispatcher contract")

    if data["contract_version"] != REQUEST_VERSION:
        raise ValueError("unsupported request contract")

    request_id = data["request_id"]
    if (
        not isinstance(request_id, str)
        or not REQUEST_ID_RE.fullmatch(request_id)
        or request_id != filename_id
    ):
        raise ValueError("request_id does not match filename")

    title = data["title"]
    task = data["task"]
    if (
        not isinstance(title, str)
        or not 8 <= len(title.strip()) <= 180
        or any(ord(char) < 32 for char in title)
    ):
        raise ValueError("invalid request title")

    if (
        not isinstance(task, str)
        or not 30 <= len(task.strip()) <= 12000
    ):
        raise ValueError("invalid request task")

    if data["task_type"] not in TASK_TYPES:
        raise ValueError("invalid task_type")

    _validate_string_list(data["acceptance_criteria"], "acceptance_criteria")
    _validate_string_list(data["constraints"], "constraints")
    _validate_string_list(data["allowed_paths"], "allowed_paths")

    for path in data["allowed_paths"]:
        normalized = path.replace("\\", "/")
        parts = [part.lower() for part in normalized.split("/")]
        if (
            normalized.startswith("/")
            or ".." in parts
            or any(part in DENY_PARTS for part in parts)
        ):
            raise ValueError("unsafe allowed_path")

    requested_by = data["requested_by"]
    if (
        not isinstance(requested_by, str)
        or len(requested_by) > 100
        or any(ord(char) < 32 for char in requested_by)
    ):
        raise ValueError("invalid requested_by")

    if not _timestamp_is_aware(data["created_at"]):
        raise ValueError("invalid request timestamp")

    if data["status"] not in {"queued", "processed", "rejected"}:
        raise ValueError("invalid request status")

    expected_status = {
        "queued": "queued",
        "processed": "processed",
        "rejected": "rejected",
    }.get(category)

    if expected_status is None or data["status"] != expected_status:
        raise ValueError("request status does not match directory")

    if data["approval_required"] is not True:
        raise ValueError("approval_required must be true")

    if data["execution_enabled"] is not False:
        raise ValueError("execution must remain disabled")

    if data["publishing_enabled"] is not False:
        raise ValueError("publishing must remain disabled")

    if type(data["permitted_cost"]) is not int or data["permitted_cost"] != 0:
        raise ValueError("permitted_cost must be integer zero")

    return {
        "id": request_id,
        "category": category,
        "status": data["status"],
        "created_at": data["created_at"],
    }


def _validate_report(data, filename_id):
    if set(data) != REPORT_FIELDS:
        raise ValueError("report fields do not match Result Relay contract")

    if data["schema_version"] != 1 or type(data["schema_version"]) is not int:
        raise ValueError("unsupported report schema")

    if not _timestamp_is_aware(data["created_at"]):
        raise ValueError("invalid report timestamp")

    if not isinstance(data["task_id"], str) or len(data["task_id"]) > 200000:
        raise ValueError("invalid report task_id")

    for field in ("command", "stdout", "stderr"):
        value = data[field]
        if not isinstance(value, str) or len(value) > 200000:
            raise ValueError(f"invalid report {field}")

    if not data["command"].strip():
        raise ValueError("report command is empty")

    exit_code = data["exit_code"]
    if isinstance(exit_code, bool) or not isinstance(exit_code, int):
        raise ValueError("invalid report exit_code")

    expected_status = "success" if exit_code == 0 else "failed"
    if data["status"] != expected_status:
        raise ValueError("report status does not match exit_code")

    if data["source"] != "termux":
        raise ValueError("invalid report source")

    if data["network_used"] != "unknown":
        raise ValueError("unexpected report network_used")

    return {
        "id": filename_id,
        "category": "reports",
        "status": data["status"],
        "exit_code": exit_code,
        "created_at": data["created_at"],
    }


def read_directory(label, directory):
    try:
        fd = _open_directory(directory)
    except FileNotFoundError:
        return []

    try:
        names = sorted(name for name in os.listdir(fd) if name.endswith(".json"))
        if len(names) > MAX_ITEMS:
            raise ValueError(f"{label}: item limit exceeded")

        result = []
        for name in names:
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode):
                raise OSError(f"{label}: non-regular entry rejected")

            data = _read_json_entry(fd, name)
            if not isinstance(data, dict):
                raise ValueError(f"{label}: invalid JSON object")

            filename_id = Path(name).stem

            if label == "reports":
                if not REPORT_NAME_RE.fullmatch(filename_id):
                    raise ValueError("invalid report filename")
                item = _validate_report(data, filename_id)
            else:
                item = _validate_request(data, filename_id, label)

            result.append(item)

        return result
    finally:
        os.close(fd)


def get_status():
    items = []
    counts = {label: 0 for label, _ in SOURCES}

    for label, directory in SOURCES:
        found = read_directory(label, directory)
        counts[label] = len(found)
        items.extend(found)

    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "read_only": True,
        "counts": counts,
        "total": len(items),
        "items": items,
    }
