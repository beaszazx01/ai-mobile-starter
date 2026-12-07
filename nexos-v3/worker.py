"""Disabled-only Worker snapshot for Nexos Aethel.

Execution and provider network access are intentionally unavailable.
"""

def task_is_safe_to_process(task):
    return False


def api_json(url, body=None):
    raise RuntimeError("BLOCKED: provider network access disabled")


def main():
    print("WORKER BLOCKED: trusted approval and zero-cost verification unavailable")
    return 4


if __name__ == "__main__":
    raise SystemExit(main())
