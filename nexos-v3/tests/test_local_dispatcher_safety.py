import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys

import nexus_dispatcher as d


class LocalDispatcherSafetyTests(unittest.TestCase):
    def request(self):
        return {
            "request_id": "offline-test-001",
            "title": "Offline safety test",
            "task": "This is a sufficiently long local-only task request for validation.",
            "approval_required": True,
            "execution_enabled": False,
            "publishing_enabled": False,
        }

    def test_valid_request_keeps_all_safety_flags(self):
        result = d.validate_request(self.request())
        self.assertIs(result["approval_required"], True)
        self.assertIs(result["execution_enabled"], False)
        self.assertIs(result["publishing_enabled"], False)

    def test_missing_approval_is_rejected(self):
        data = self.request()
        del data["approval_required"]
        with self.assertRaises(ValueError):
            d.validate_request(data)

    def test_enabled_execution_is_rejected(self):
        data = self.request()
        data["execution_enabled"] = True
        with self.assertRaises(ValueError):
            d.validate_request(data)

    def test_enabled_publishing_is_rejected(self):
        data = self.request()
        data["publishing_enabled"] = True
        with self.assertRaises(ValueError):
            d.validate_request(data)

    def test_dispatcher_paths_are_isolated_to_repository_snapshot(self):
        snapshot = Path(d.__file__).resolve().parent
        self.assertEqual(d.BASE, snapshot)
        self.assertEqual(d.OUTBOX, snapshot / "dispatcher" / "outbox")
        self.assertEqual(d.PROCESSED, snapshot / "dispatcher" / "processed")
        self.assertEqual(d.REJECTED, snapshot / "dispatcher" / "rejected")
        self.assertEqual(d.LOG, snapshot / "logs" / "dispatcher.log")

    def test_submit_writes_only_to_local_outbox(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = (d.OUTBOX, d.PROCESSED)
            try:
                d.OUTBOX = Path(tmp) / "outbox"
                d.PROCESSED = Path(tmp) / "processed"
                rid = d.submit(self.request())
                saved = json.loads((d.OUTBOX / f"{rid}.json").read_text())
                self.assertEqual(saved["request_id"], rid)
                self.assertFalse((d.PROCESSED / f"{rid}.json").exists())
            finally:
                d.OUTBOX, d.PROCESSED = old

    def test_github_api_is_hard_blocked_before_network(self):
        with patch("urllib.request.urlopen", side_effect=AssertionError("network called")) as net:
            with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
                d.github_api("/issues", {"title": "must not publish"})
            net.assert_not_called()

    def test_run_and_once_are_rejected(self):
        for command in ("run", "once"):
            with patch.object(sys, "argv", ["nexus_dispatcher.py", command]):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    self.assertEqual(d.main(), 4)
                self.assertIn("BLOCKED", output.getvalue())

    def test_direct_dispatch_file_is_blocked_without_touching_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "queued.json"
            path.write_text('{"keep": true}', encoding="utf-8")
            before = path.read_text(encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
                d.dispatch_file(path)

            self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_direct_run_loop_is_blocked_without_creating_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = (d.OUTBOX, d.PROCESSED)
            try:
                d.OUTBOX = Path(tmp) / "outbox"
                d.PROCESSED = Path(tmp) / "processed"

                with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
                    d.run_loop()

                self.assertFalse(d.OUTBOX.exists())
                self.assertFalse(d.PROCESSED.exists())
            finally:
                d.OUTBOX, d.PROCESSED = old

    def test_watchdog_is_inert(self):
        path = Path(__file__).resolve().parents[1] / "nexus_watchdog.sh"
        content = path.read_text()
        self.assertIn("BLOCKED:", content)
        self.assertIn("exit 0", content)
        self.assertNotIn("nohup python", content)
        self.assertNotIn("while true", content)


if __name__ == "__main__":
    unittest.main()
