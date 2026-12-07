"""Fail-closed safety gates for Nexos Aethel."""


def zero_cost_gate(evidence, provider=None, now=None):
    """Reject all evidence until a trusted zero-cost verifier exists."""
    return False


def approval_gate(task):
    """Reject all tasks until a trusted approval authority exists."""
    return False


def action_gate(task, action, evidence=None):
    """Deny every action until trusted safety gates are implemented."""
    return False
