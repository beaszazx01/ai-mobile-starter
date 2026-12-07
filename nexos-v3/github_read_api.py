#!/usr/bin/env python3
"""NEXOS Phase 1: strictly read-only GitHub Issues API."""

import json
import re
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPO = "beaszazx01/ai-mobile-starter"
BASE_URL = f"https://api.github.com/repos/{REPO}"
TOKEN_FILE = Path.home() / ".config/nexus/github.token"
ISSUES_URL = BASE_URL + "/issues?state=open&labels=nexus-task&per_page=50"
MAX_RESPONSE_BYTES = 1_000_000
TIMEOUT_SECONDS = 20



class NoRedirectHandler(HTTPRedirectHandler):
    """Never follow redirects; keep credentials on the approved API request."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _read_token():
    try:
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _get_json(url):
    token = _read_token()
    if not token:
        raise RuntimeError("GitHub read blocked: token unavailable")

    if not url.startswith(BASE_URL + "/"):
        raise ValueError("URL outside approved GitHub repository")

    request = Request(
        url,
        headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "User-Agent": "NEXOS-ReadOnly-Worker",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        method="GET",
    )

    with build_opener(NoRedirectHandler).open(request, timeout=TIMEOUT_SECONDS) as response:
        raw = response.read(MAX_RESPONSE_BYTES + 1)

    if len(raw) > MAX_RESPONSE_BYTES:
        raise ValueError("GitHub response exceeds size limit")

    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid GitHub JSON response") from exc


def _validate_issue_number(number):
    if isinstance(number, bool) or not isinstance(number, int) or number <= 0:
        raise ValueError("Invalid issue number")
    return number


def list_open_tasks():
    data = _get_json(ISSUES_URL)
    if not isinstance(data, list):
        raise ValueError("Unexpected GitHub issues response")

    return [
        item for item in data
        if isinstance(item, dict) and "pull_request" not in item
    ]


def get_task(number):
    number = _validate_issue_number(number)
    data = _get_json(f"{BASE_URL}/issues/{number}")
    if not isinstance(data, dict) or "pull_request" in data:
        raise ValueError("Requested item is not an issue")
    return data


def list_task_comments(number):
    number = _validate_issue_number(number)
    data = _get_json(
        f"{BASE_URL}/issues/{number}/comments?per_page=100"
    )
    if not isinstance(data, list):
        raise ValueError("Unexpected GitHub comments response")
    return [item for item in data if isinstance(item, dict)]


def print_task(task):
    print(f"\nISSUE #{task.get('number', '?')}")
    print("TITLE:", str(task.get("title", ""))[:200])
    print("STATE:", task.get("state", "unknown"))
    print("BODY:")
    print(str(task.get("body") or "")[:4000])


if __name__ == "__main__":
    tasks = list_open_tasks()
    print("GITHUB_READ_API=READY")
    print("TASK_COUNT=" + str(len(tasks)))

    for task in tasks:
        print_task(task)
