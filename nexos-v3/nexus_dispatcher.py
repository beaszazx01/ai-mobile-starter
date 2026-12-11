#!/usr/bin/env python3
"""Nexos Aethel local request Dispatcher.

Validates and stores local task requests only. GitHub publishing, task polling,
worker execution, and project-code execution are disabled in this snapshot.
This module does not change safety flags.
"""
from __future__ import annotations
import argparse
import json
import os
import re
import sys
import time
import uuid
from pathlib import Path
from nexus_io import append_text, atomic_json_write, ensure_safe_directory, file_lock, read_json

BASE = Path(__file__).resolve().parent
REPO = "beaszazx01/ai-mobile-starter"
TOKEN_FILE = Path.home() / ".config/nexus/github.token"
OUTBOX = BASE / "dispatcher" / "outbox"
PROCESSED = BASE / "dispatcher" / "processed"
REJECTED = BASE / "dispatcher" / "rejected"
LOCK_FILE = BASE / "dispatcher" / "dispatcher.lock"
LOG = BASE / "logs" / "dispatcher.log"
POLL_SECONDS = 5
MAX_REQUEST_BYTES = 24000
CONTRACT_VERSION = "nexos.task.v1"
REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
ALLOWED_FIELDS = {
    "request_id", "title", "task", "task_type", "acceptance_criteria",
    "constraints", "allowed_paths", "requested_by",
    "created_at", "status", "approval_required",
    "execution_enabled", "publishing_enabled", "permitted_cost",
    "contract_version"
}
ALLOWED_TYPES = {"analysis", "bugfix", "feature", "documentation", "research", "maintenance"}
DENY_PARTS = {".git", ".env", "secrets", "credentials", "node_modules", "__pycache__"}


def atomic_json(path: Path, data: dict) -> None:
    """Compatibility wrapper around the shared safe JSON writer."""
    atomic_json_write(path, data)


def log(message: str) -> None:
    timestamp = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    append_text(LOG, timestamp + " " + message[:1000] + "\n")


def clean_list(value, field: str, max_items: int = 20) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or len(value) > max_items:
        raise ValueError(f"{field} must be a list of at most {max_items} strings")
    out = []
    for item in value:
        if not isinstance(item, str) or not item.strip() or len(item) > 500:
            raise ValueError(f"invalid item in {field}")
        out.append(item.strip())
    return out


def validate_request(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("request must be a JSON object")
    unknown = set(data) - ALLOWED_FIELDS
    if unknown:
        raise ValueError("unsupported fields: " + ", ".join(sorted(unknown)))
    contract_version = data.get("contract_version")
    if not isinstance(contract_version, str) or contract_version != CONTRACT_VERSION:
        raise ValueError("unsupported or missing contract_version")

    if data.get("approval_required") is not True:
        raise ValueError("approval_required must be explicitly true")
    if data.get("execution_enabled") is not False or data.get("publishing_enabled") is not False:
        raise ValueError("execution and publishing must remain explicitly disabled")
    permitted_cost = data.get("permitted_cost")
    if type(permitted_cost) is not int or permitted_cost != 0:
        raise ValueError("permitted_cost must be explicitly integer 0")
    if data.get("status", "queued") != "queued":
        raise ValueError("request status must be queued")
    title = data.get("title")
    task = data.get("task")
    if not isinstance(title, str) or not 8 <= len(title.strip()) <= 180 or any(ord(c) < 32 for c in title):
        raise ValueError("title must be 8..180 characters")
    if not isinstance(task, str) or not 30 <= len(task.strip()) <= 12000:
        raise ValueError("task must be 30..12000 characters")
    task_type = data.get("task_type", "analysis")
    if task_type not in ALLOWED_TYPES:
        raise ValueError("unsupported task_type")
    request_id = data.get("request_id") or uuid.uuid4().hex
    if not isinstance(request_id, str) or not REQUEST_ID_RE.fullmatch(request_id):
        raise ValueError("request_id must be 8..64 letters, digits, '_' or '-'")
    allowed_paths = clean_list(data.get("allowed_paths"), "allowed_paths")
    for path in allowed_paths:
        normalized = path.replace("\\", "/")
        parts = [p.lower() for p in normalized.split("/")]
        if normalized.startswith("/") or ".." in parts or any(p in DENY_PARTS for p in parts):
            raise ValueError("unsafe path in allowed_paths")
    requested_by = data.get("requested_by", "ChatGPT Supervisor")
    if not isinstance(requested_by, str) or len(requested_by) > 100 or any(ord(c) < 32 for c in requested_by):
        raise ValueError("invalid requested_by")
    return {
        "contract_version": CONTRACT_VERSION,
        "request_id": request_id,
        "title": title.strip(),
        "task": task.strip(),
        "task_type": task_type,
        "acceptance_criteria": clean_list(data.get("acceptance_criteria"), "acceptance_criteria"),
        "constraints": clean_list(data.get("constraints"), "constraints"),
        "allowed_paths": allowed_paths,
        "requested_by": requested_by.strip(),
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "status": "queued",
        "approval_required": True,
        "execution_enabled": False,
        "publishing_enabled": False,
        "permitted_cost": 0,
    }


def submit(data: dict) -> str:
    request = validate_request(data)

    # Reject symlinked path components before creating or using queue folders.
    ensure_safe_directory(OUTBOX)
    ensure_safe_directory(PROCESSED)

    path = OUTBOX / (request["request_id"] + ".json")
    done = PROCESSED / (request["request_id"] + ".json")
    lock_path = OUTBOX.parent / LOCK_FILE.name

    with file_lock(lock_path):
        if os.path.lexists(done):
            raise ValueError("request_id already processed")

        if os.path.lexists(path):
            existing = read_json(path)
            comparable = {k: v for k, v in existing.items() if k != "created_at"}
            candidate = {k: v for k, v in request.items() if k != "created_at"}
            if comparable != candidate:
                raise ValueError("request_id already queued with different content")
            return request["request_id"]

        atomic_json(path, request)
        return request["request_id"]


def github_api(path: str, body: dict | None = None):
    raise RuntimeError("BLOCKED: Dispatcher GitHub access is disabled")


def dispatch_file(path: Path) -> bool:
    raise RuntimeError("BLOCKED: Dispatcher is local-submit-only")


def run_loop(once: bool = False) -> int:
    raise RuntimeError("BLOCKED: Dispatcher run loop is disabled")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="NEXOS local request validator; publishing and execution disabled"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    submit_parser = sub.add_parser("submit", help="validate and queue a local JSON request")
    source = submit_parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--json", dest="json_path")
    source.add_argument("--stdin", action="store_true")

    sub.add_parser("run", help="disabled")
    sub.add_parser("once", help="disabled")

    args = parser.parse_args()

    if args.command != "submit":
        print("BLOCKED: Dispatcher run/once disabled; local submit only.", flush=True)
        return 4

    raw = sys.stdin.read() if args.stdin else Path(args.json_path).read_text(encoding="utf-8")
    if len(raw.encode("utf-8")) > MAX_REQUEST_BYTES:
        raise SystemExit("Request too large")
    rid = submit(json.loads(raw))
    print("QUEUED:", rid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
