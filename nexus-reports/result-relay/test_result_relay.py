import json
import sys
import tempfile
import unittest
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


    def test_run_command_captures_output(self):
        with tempfile.TemporaryDirectory() as temp:
            path, exit_code = run_command(
                [sys.executable, "-c", "print('relay-run-ok')"],
                output_dir=temp,
            )
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 0)
            self.assertEqual(saved["stdout"].strip(), "relay-run-ok")
            self.assertEqual(saved["status"], "success")

    def test_run_command_does_not_use_a_shell(self):
        with tempfile.TemporaryDirectory() as temp:
            literal = "value; this-is-not-a-shell-command"
            path, exit_code = run_command(
                [sys.executable, "-c", "import sys; print(sys.argv[1])", literal],
                output_dir=temp,
            )
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 0)
            self.assertEqual(saved["stdout"].strip(), literal)


    def test_run_command_timeout_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            path, exit_code = run_command(
                [sys.executable, "-c", "import time; time.sleep(2)"],
                output_dir=temp,
                timeout=0.05,
            )
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 124)
            self.assertEqual(saved["exit_code"], 124)
            self.assertEqual(saved["status"], "failed")
            self.assertIn("timed out", saved["stderr"])


if __name__ == "__main__":
    unittest.main()
