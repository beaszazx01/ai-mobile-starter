"""Disabled-only GitHub Bridge snapshot for Nexos Aethel.

GitHub API access, polling, and publishing are intentionally unavailable.
"""


def github_api(path, body=None):
    raise RuntimeError("BLOCKED: all GitHub API access disabled")
