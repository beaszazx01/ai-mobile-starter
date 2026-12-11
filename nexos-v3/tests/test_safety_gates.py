import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import nexus_dispatcher as dispatcher
from worker import task_is_safe_to_process


class WorkerGateTests(unittest.TestCase):
    def test_rejects_task_without_trusted_approval(self):
        self.assertFalse(task_is_safe_to_process({
            "status": "queued",
            "approval_required": True,
            "execution_enabled": False,
            "publishing_enabled": False
        }))

    def test_rejects_missing_or_unsafe_flags(self):
        cases = [
            {"status": "queued", "execution_enabled": False},
            {"status": "queued", "approval_required": False, "execution_enabled": False},
            {"status": "queued", "approval_required": True},
            {"status": "queued", "approval_required": True, "execution_enabled": False},
            {"status": "queued", "approval_required": True, "execution_enabled": True},
            {"status": "queued", "approval_required": True, "execution_enabled": False, "publishing_enabled": True},
            {"status": "processing", "approval_required": True, "execution_enabled": False},
        ]
        for task in cases:
            with self.subTest(task=task):
                self.assertFalse(task_is_safe_to_process(task))


class DispatcherGateTests(unittest.TestCase):
    def request(self, **overrides):
        data = {
            "contract_version": "nexos.task.v1",
            "request_id": "safety-123456",
            "title": "Test explicit approval gate",
            "task": "Verify that dispatcher requires explicit approval before queueing work.",
            "task_type": "analysis",
            "approval_required": True,
            "execution_enabled": False,
            "publishing_enabled": False,
            "permitted_cost": 0,
        }
        data.update(overrides)
        return data

    def test_requires_explicit_approval(self):
        for value in (None, False):
            data = self.request()
            if value is None:
                data.pop("approval_required")
            else:
                data["approval_required"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                dispatcher.validate_request(data)

    def test_preserves_approval_and_disabled_flags(self):
        result = dispatcher.validate_request(self.request())
        self.assertIs(result["approval_required"], True)
        self.assertIs(result["execution_enabled"], False)
        self.assertIs(result["publishing_enabled"], False)
        self.assertEqual(result["contract_version"], "nexos.task.v1")


if __name__ == "__main__":
    unittest.main()
