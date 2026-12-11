import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from result_relay import build_report, run_command, write_report


class ResultRelayTests(unittest.TestCase):
    def test_success_report(self):
        report = build_report({
            "command": "python -m unittest",
            "stdout": "OK",
            "stderr": "",
            "exit_code": 0,
        })
        self.assertEqual(report["status"], "success")
        self.assertEqual(report["exit_code"], 0)
        self.assertEqual(report["network_used"], "unknown")

    def test_failed_report(self):
        report = build_report({
            "command": "python test.py",
            "stderr": "test failed",
            "exit_code": 1,
        })
        self.assertEqual(report["status"], "failed")

    def test_redacts_common_secrets(self):
        report = build_report({
            "command": "run --api-key=abc123secret",
            "stdout": "token=ghp_" + ("A" * 30),
            "stderr": "Authorization: Bearer private-token",
            "exit_code": 0,
        })
        combined = json.dumps(report)
        self.assertNotIn("abc123secret", combined)
        self.assertNotIn("ghp_" + ("A" * 30), combined)
        self.assertNotIn("private-token", combined)

    def test_rejects_unknown_fields(self):
        with self.assertRaises(ValueError):
            build_report({
                "command": "test",
                "exit_code": 0,
                "api_key": "must-not-be-accepted",
            })

    def test_rejects_invalid_exit_code(self):
        for value in (True, "0", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    build_report({
                        "command": "test",
                        "exit_code": value,
                    })

    def test_rejects_oversized_output(self):
        with self.assertRaises(ValueError):
            build_report({
                "command": "test",
                "stdout": "x" * 200_001,
                "exit_code": 0,
            })

    def test_rejects_timezone_naive_timestamp(self):
        with self.assertRaises(ValueError):
            build_report(
                {"command": "test", "exit_code": 0},
                now=datetime(2026, 12, 5),
            )

    def test_writes_json_report_atomically(self):
        with tempfile.TemporaryDirectory() as temp:
            path = write_report(
                {
                    "task_id": "offline-test",
                    "command": "unit test",
                    "stdout": "passed",
                    "exit_code": 0,
                },
                output_dir=temp,
            )
            self.assertTrue(path.is_file())
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["task_id"], "offline-test")
            self.assertEqual(saved["status"], "success")


    def test_run_command_is_blocked_before_report_creation(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("result_relay.write_report") as write:
                with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
                    run_command(["arbitrary-command", "argument"], output_dir=temp)
                write.assert_not_called()

            self.assertEqual(list(Path(temp).iterdir()), [])


    def test_run_command_never_calls_subprocess(self):
        with patch("subprocess.run") as execute:
            with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
                run_command(["arbitrary-command"])
            execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
