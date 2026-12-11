#!/usr/bin/env python3
"""Deterministic offline planning for queued Nexos Aethel tasks.

Planning only. No shell execution, network access, source modification,
task movement, or execution-state changes.
"""
import os
from pathlib import Path

import task_status
from nexus_io import atomic_json_write, read_json


MAX_TASKS = 100

PLAN_STEPS = {
    "analysis": [
        "Review the task requirements and constraints.",
        "Identify relevant components and dependencies.",
        "Prepare findings and evidence requirements.",
    ],
    "bugfix": [
        "Identify the expected and observed behavior.",
        "Locate the affected component and reproduce the issue safely.",
        "Define the smallest correction and regression checks.",
    ],
    "feature": [
        "Review the requested behavior and acceptance criteria.",
        "Identify existing components that can be reused.",
        "Define implementation boundaries and verification tests.",
    ],
    "documentation": [
        "Identify the documentation scope and intended audience.",
        "Check relevant source material for accuracy.",
        "Prepare the documentation changes and review criteria.",
    ],
    "research": [
        "Break the research question into verifiable subquestions.",
        "Identify evidence and source requirements.",
        "Prepare findings while recording uncertainty and limitations.",
    ],
    "maintenance": [
        "Inspect the requested maintenance scope.",
        "Identify affected components and compatibility constraints.",
        "Define minimal changes and regression checks.",
    ],
}


def build_plan(task):
    """Build a stable plan from a validated queued request."""
    return {
        "schema_version": 1,
        "request_id": task["request_id"],
        "created_at": task["created_at"],
        "status": "planned",
        "planning_method": "deterministic_rules",
        "task_type": task["task_type"],
        "title": task["title"],
        "steps": PLAN_STEPS[task["task_type"]],
        "acceptance_criteria": task["acceptance_criteria"],
        "constraints": task["constraints"],
        "allowed_paths": task["allowed_paths"],
        "source_status": "queued",
        "execution_performed": False,
        "network_used": False,
        "approval_required": True,
        "execution_enabled": False,
        "publishing_enabled": False,
        "permitted_cost": 0,
    }


def plan_pending_tasks(outbox=None, plans_dir=None):
    """Create idempotent plans for valid tasks in the canonical Outbox."""
    source = Path(outbox) if outbox is not None else task_status.OUTBOX
    destination = (
        Path(plans_dir)
        if plans_dir is not None
        else task_status.BASE / "reports" / "plans"
    )

    try:
        directory_fd = task_status._open_directory(source)
    except FileNotFoundError:
        return []

    plans = []
    try:
        names = sorted(name for name in os.listdir(directory_fd)
                       if name.endswith(".json"))
        if len(names) > MAX_TASKS:
            raise ValueError("Outbox item limit exceeded")

        for name in names:
            filename_id = Path(name).stem
            data = task_status._read_json_entry(directory_fd, name)

            if not isinstance(data, dict):
                raise ValueError("Task must be a JSON object")

            task_status._validate_request(data, filename_id, "queued")
            plan = build_plan(data)
            target = destination / (filename_id + ".json")

            if os.path.lexists(target):
                existing = read_json(target)
                if existing != plan:
                    raise ValueError(
                        "Conflicting existing plan: " + filename_id
                    )
            else:
                atomic_json_write(target, plan)

            plans.append(plan)
    finally:
        os.close(directory_fd)

    return plans
