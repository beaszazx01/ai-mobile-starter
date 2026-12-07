import unittest
from datetime import datetime, timezone

from safety_core import zero_cost_gate, approval_gate, action_gate


NOW = datetime.now(timezone.utc)


def evidence(**overrides):
    data = {
        "provider": "test-provider",
        "status": "verified",
        "cost_model": "zero_cost",
        "billing_exposure": False,
        "payment_method_required": False,
        "quota_available": True,
        "terms_verified": True,
        "source": "offline-test-fixture",
        "checked_at": NOW.isoformat(),
    }
    data.update(overrides)
    return data


def approved_task(**overrides):
    data = {
        "approval_required": True,
        "approval_status": "approved",
        "approved_by": "offline-test",
        "approved_at": NOW.isoformat(),
        "provider": "test-provider",
        "provider_enabled": True,
        "execution_enabled": False,
        "publishing_enabled": False,
    }
    data.update(overrides)
    return data


class ZeroCostTests(unittest.TestCase):
    def test_complete_evidence_is_rejected_without_trusted_verifier(self):
        self.assertFalse(zero_cost_gate(evidence(), "test-provider", NOW))

    def test_rejects_missing_or_unsafe_evidence(self):
        for field, value in (
            ("status", "unknown"),
            ("cost_model", "metered"),
            ("billing_exposure", True),
            ("payment_method_required", True),
            ("quota_available", False),
            ("terms_verified", False),
            ("source", ""),
            ("checked_at", "invalid"),
        ):
            with self.subTest(field=field):
                self.assertFalse(
                    zero_cost_gate(evidence(**{field: value}), now=NOW)
                )

    def test_rejects_stale_future_and_wrong_provider(self):
        old = (NOW.replace(year=NOW.year - 1)).isoformat()
        future = (NOW.replace(year=NOW.year + 1)).isoformat()
        self.assertFalse(zero_cost_gate(evidence(checked_at=old), now=NOW))
        self.assertFalse(zero_cost_gate(evidence(checked_at=future), now=NOW))
        self.assertFalse(zero_cost_gate(evidence(), "other-provider", NOW))


class ApprovalTests(unittest.TestCase):
    def test_complete_approval_is_rejected_without_trusted_authority(self):
        self.assertFalse(approval_gate(approved_task()))
        for change in (
            {"approval_required": False},
            {"approval_status": "pending"},
            {"approval_status": None},
            {"approved_by": ""},
            {"approved_at": "invalid"},
        ):
            with self.subTest(change=change):
                self.assertFalse(approval_gate(approved_task(**change)))

    def test_approval_does_not_enable_any_action(self):
        task = approved_task()
        for action in ("analysis", "provider", "execution", "publishing", "unknown"):
            with self.subTest(action=action):
                self.assertFalse(action_gate(task, action))

    def test_provider_requires_zero_cost_evidence(self):
        task = approved_task()
        self.assertFalse(action_gate(task, "provider"))
        self.assertFalse(action_gate(task, "provider", evidence(
            billing_exposure=True
        )))
        self.assertFalse(action_gate(task, "provider", evidence()))

    def test_unknown_action_is_denied(self):
        self.assertFalse(action_gate(approved_task(), "unknown"))


class ExternalAccessTests(unittest.TestCase):
    def test_worker_api_is_blocked_before_network(self):
        import worker
        with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
            worker.api_json("https://invalid.example")

    def test_dispatcher_api_is_blocked_before_network(self):
        import nexus_dispatcher
        with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
            nexus_dispatcher.github_api("/issues")

    def test_bridge_api_is_blocked_before_network(self):
        import github_bridge
        with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
            github_bridge.github_api("/issues")

    def test_worker_main_stops_before_provider_discovery(self):
        import worker
        self.assertEqual(worker.main(), 4)


if __name__ == "__main__":
    unittest.main()
