import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plan_worker


def valid_request(request_id="request-12345678"):
    return {
        "contract_version": "nexos.task.v1",
        "request_id": request_id,
        "title": "Implement a safe planning feature",
        "task": (
            "Create a deterministic local plan and verify its "
            "acceptance criteria without executing project code."
        ),
        "task_type": "feature",
        "acceptance_criteria": ["Plan is saved", "Original task is unchanged"],
        "constraints": ["No shell execution", "No network access"],
        "allowed_paths": ["nexos-v3"],
        "requested_by": "ChatGPT Supervisor",
        "created_at": "2026-12-11T10:00:00+00:00",
        "status": "queued",
        "approval_required": True,
        "execution_enabled": False,
        "publishing_enabled": False,
        "permitted_cost": 0,
    }


class PlanWorkerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path.home())
        self.root = Path(self.temp.name)
        self.outbox = self.root / "dispatcher" / "outbox"
        self.plans = self.root / "reports" / "plans"
        self.outbox.mkdir(parents=True)
        self.addCleanup(self.temp.cleanup)

    def write_task(self, data=None, filename_id="request-12345678"):
        path = self.outbox / f"{filename_id}.json"
        path.write_text(
            json.dumps(data if data is not None else valid_request(filename_id)),
            encoding="utf-8",
        )
        return path

    def run_planner(self):
        return plan_worker.plan_pending_tasks(
            outbox=self.outbox,
            plans_dir=self.plans,
        )

    def test_creates_rule_based_plan_without_changing_queued_task(self):
        task_path = self.write_task()
        original = task_path.read_bytes()

        plans = self.run_planner()

        self.assertEqual(len(plans), 1)
        self.assertEqual(plans[0]["request_id"], "request-12345678")
        self.assertEqual(plans[0]["status"], "planned")
        self.assertEqual(plans[0]["planning_method"], "deterministic_rules")
        self.assertFalse(plans[0]["execution_performed"])
        self.assertFalse(plans[0]["execution_enabled"])
        self.assertFalse(plans[0]["publishing_enabled"])
        self.assertTrue(plans[0]["approval_required"])
        self.assertEqual(plans[0]["permitted_cost"], 0)
        self.assertTrue(plans[0]["steps"])
        self.assertEqual(task_path.read_bytes(), original)
        self.assertTrue((self.plans / "request-12345678.json").is_file())

    def test_rejects_unsafe_safety_flags(self):
        data = valid_request()
        data["execution_enabled"] = True
        self.write_task(data)

        with self.assertRaises(ValueError):
            self.run_planner()

        self.assertFalse(self.plans.exists())

    def test_rejects_filename_and_request_id_mismatch(self):
        self.write_task(valid_request("different-request-123"), "request-12345678")

        with self.assertRaises(ValueError):
            self.run_planner()

    def test_does_not_overwrite_conflicting_existing_plan(self):
        self.write_task()
        self.plans.mkdir(parents=True)
        target = self.plans / "request-12345678.json"
        target.write_text('{"existing":"different"}', encoding="utf-8")
        original = target.read_bytes()

        with self.assertRaises(ValueError):
            self.run_planner()

        self.assertEqual(target.read_bytes(), original)

    def test_rejects_symlinked_task_file(self):
        outside = self.root / "outside.json"
        outside.write_text(json.dumps(valid_request()), encoding="utf-8")
        (self.outbox / "request-12345678.json").symlink_to(outside)

        with self.assertRaises(OSError):
            self.run_planner()

    def test_empty_outbox_returns_no_plans(self):
        self.assertEqual(self.run_planner(), [])
        self.assertFalse(self.plans.exists())


if __name__ == "__main__":
    unittest.main()
