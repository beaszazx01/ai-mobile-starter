import contextlib
import io
import json
import multiprocessing as mp
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import nexus_dispatcher as d




def _concurrent_dispatcher_submit(outbox, processed, barrier, results, title):
    d.OUTBOX = Path(outbox)
    d.PROCESSED = Path(processed)
    data = {
        "contract_version": "nexos.task.v1",
        "request_id": "race-test-001",
        "title": title,
        "task": "Verify concurrent duplicate submission safely.",
        "approval_required": True,
        "execution_enabled": False,
        "publishing_enabled": False,
        "permitted_cost": 0,
    }
    try:
        barrier.wait(timeout=10)
        results.put(("OK", d.submit(data)))
    except Exception as exc:
        results.put((type(exc).__name__, str(exc)))


class LocalDispatcherSafetyTests(unittest.TestCase):
    def request(self):
        return {
            "contract_version": "nexos.task.v1",
            "request_id": "offline-test-001",
            "title": "Offline safety test",
            "task": "This is a sufficiently long local-only task request for validation.",
            "approval_required": True,
            "execution_enabled": False,
            "publishing_enabled": False,
            "permitted_cost": 0,
        }

    def test_valid_request_keeps_all_safety_flags(self):
        result = d.validate_request(self.request())
        self.assertIs(result["approval_required"], True)
        self.assertIs(result["execution_enabled"], False)
        self.assertIs(result["publishing_enabled"], False)
        self.assertIs(type(result["permitted_cost"]), int)
        self.assertEqual(result["permitted_cost"], 0)

    def test_missing_contract_version_is_rejected(self):
        data = self.request()
        del data["contract_version"]
        with self.assertRaises(ValueError):
            d.validate_request(data)

    def test_invalid_contract_version_type_is_rejected(self):
        for value in (None, True, 1, 1.0, [], {}):
            with self.subTest(value=value):
                data = self.request()
                data["contract_version"] = value
                with self.assertRaises(ValueError):
                    d.validate_request(data)

    def test_unsupported_contract_version_is_rejected(self):
        for value in ("nexos.task.v0", "nexos.task.v2", "unknown"):
            with self.subTest(value=value):
                data = self.request()
                data["contract_version"] = value
                with self.assertRaises(ValueError):
                    d.validate_request(data)

    def test_missing_permitted_cost_is_rejected(self):
        data = self.request()
        del data["permitted_cost"]
        with self.assertRaises(ValueError):
            d.validate_request(data)

    def test_nonzero_or_non_integer_permitted_cost_is_rejected(self):
        for value in (True, False, 0.0, 1, -1, 0.01, "0", None):
            with self.subTest(value=value):
                data = self.request()
                data["permitted_cost"] = value
                with self.assertRaises(ValueError):
                    d.validate_request(data)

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

    def test_duplicate_request_returns_existing_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = d.OUTBOX, d.PROCESSED
            try:
                d.OUTBOX = Path(tmp) / "outbox"
                d.PROCESSED = Path(tmp) / "processed"
                request = self.request()
                first = d.submit(request)
                second = d.submit(request)
                self.assertEqual(first, second)
                self.assertEqual(len(list(d.OUTBOX.glob("*.json"))), 1)
            finally:
                d.OUTBOX, d.PROCESSED = old

    def test_duplicate_request_id_with_changed_content_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = d.OUTBOX, d.PROCESSED
            try:
                d.OUTBOX = Path(tmp) / "outbox"
                d.PROCESSED = Path(tmp) / "processed"
                d.submit(self.request())
                changed = self.request()
                changed["title"] = "Changed title"
                with self.assertRaisesRegex(ValueError, "different content"):
                    d.submit(changed)
            finally:
                d.OUTBOX, d.PROCESSED = old

    def _run_concurrent_submit_case(self, titles, expected):
        ctx = mp.get_context("fork")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dispatcher"
            outbox = root / "outbox"
            processed = root / "processed"
            barrier = ctx.Barrier(len(titles))
            results = ctx.Queue()
            jobs = [
                ctx.Process(
                    target=_concurrent_dispatcher_submit,
                    args=(str(outbox), str(processed), barrier, results, title),
                )
                for title in titles
            ]

            try:
                for job in jobs:
                    job.start()
                for job in jobs:
                    job.join(15)

                alive = [job for job in jobs if job.is_alive()]
                for job in alive:
                    job.terminate()
                    job.join()
                self.assertFalse(alive, "concurrent submit timed out")

                outcomes = [results.get(timeout=5) for _ in jobs]
                self.assertEqual([job.exitcode for job in jobs], [0] * len(jobs))
                self.assertEqual(
                    sorted(item[0] for item in outcomes),
                    sorted(expected),
                    str(outcomes),
                )

                files = list(outbox.glob("*.json"))
                self.assertEqual(len(files), 1)
                saved = json.loads(files[0].read_text(encoding="utf-8"))
                self.assertIn(saved["title"], titles)
            finally:
                results.close()
                results.join_thread()

    def test_concurrent_different_content_is_rejected(self):
        self._run_concurrent_submit_case(
            ["Concurrent Request A", "Concurrent Request B",
             "Concurrent Request C", "Concurrent Request D"],
            ["OK", "ValueError", "ValueError", "ValueError"],
        )

    def test_concurrent_identical_requests_are_idempotent(self):
        self._run_concurrent_submit_case(
            ["Concurrent Same Request"] * 4,
            ["OK"] * 4,
        )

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


    def test_submit_rejects_symlinked_outbox(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            external = root / "external"
            external.mkdir()
            inside = root / "inside"
            inside.mkdir()
            link = inside / "outbox"
            link.symlink_to(external, target_is_directory=True)

            old = d.OUTBOX, d.PROCESSED
            try:
                d.OUTBOX = link
                d.PROCESSED = inside / "processed"
                with self.assertRaises((ValueError, OSError)):
                    d.submit(self.request())
                self.assertEqual(list(external.iterdir()), [])
            finally:
                d.OUTBOX, d.PROCESSED = old

    def test_atomic_json_does_not_follow_predictable_temp_symlink(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "request.json"
            external = root / "external.txt"
            external.write_text("ORIGINAL", encoding="utf-8")
            temp_link = target.with_name(
                target.name + f".{os.getpid()}.tmp"
            )
            temp_link.symlink_to(external)

            d.atomic_json(target, {"safe": True})

            self.assertEqual(
                external.read_text(encoding="utf-8"), "ORIGINAL"
            )
            self.assertTrue(target.is_file())
            self.assertFalse(target.is_symlink())


if __name__ == "__main__":
    unittest.main()
