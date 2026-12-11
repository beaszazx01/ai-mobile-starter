import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import task_status as reader


def valid_request(request_id="request-12345678"):
    return {
        "contract_version": "nexos.task.v1",
        "request_id": request_id,
        "title": "Valid task title",
        "task": "This is a valid task body containing more than thirty characters.",
        "task_type": "analysis",
        "acceptance_criteria": ["Check the result"],
        "constraints": ["No execution"],
        "allowed_paths": ["nexos-v3"],
        "requested_by": "ChatGPT Supervisor",
        "created_at": "2026-12-10T10:00:00+00:00",
        "status": "queued",
        "approval_required": True,
        "execution_enabled": False,
        "publishing_enabled": False,
        "permitted_cost": 0,
    }


def valid_report():
    return {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "task_id": "request-12345678",
        "command": "offline-test",
        "stdout": "private output",
        "stderr": "",
        "exit_code": 0,
        "status": "success",
        "source": "termux",
        "network_used": "unknown",
    }


class TaskStatusTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path.home())
        self.root = Path(self.temp.name)
        self.outbox = self.root / "outbox"
        self.processed = self.root / "processed"
        self.rejected = self.root / "rejected"
        self.reports = self.root / "reports"

        self.sources = (
            ("queued", self.outbox),
            ("processed", self.processed),
            ("rejected", self.rejected),
            ("reports", self.reports),
        )
        self.patch = patch.object(reader, "SOURCES", self.sources)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.addCleanup(self.temp.cleanup)

    def write_request(self, data=None, request_id="request-12345678"):
        self.outbox.mkdir(exist_ok=True)
        path = self.outbox / f"{request_id}.json"
        path.write_text(
            json.dumps(data if data is not None else valid_request(request_id)),
            encoding="utf-8",
        )
        return path

    def write_report(self, data=None):
        self.reports.mkdir(exist_ok=True)
        path = self.reports / "result-20261210T120000-a1b2c3d4.json"
        path.write_text(
            json.dumps(data if data is not None else valid_report()),
            encoding="utf-8",
        )
        return path

    def test_missing_directories_return_empty_without_creation(self):
        result = reader.get_status()
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["counts"]["queued"], 0)
        self.assertFalse(self.outbox.exists())
        self.assertFalse(self.reports.exists())

    def test_reads_valid_dispatcher_request_as_metadata_only(self):
        self.write_request()
        result = reader.get_status()
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["items"][0]["status"], "queued")

        rendered = json.dumps(result)
        self.assertNotIn("Valid task title", rendered)
        self.assertNotIn("valid task body", rendered)
        self.assertNotIn("Check the result", rendered)

    def test_reads_valid_result_relay_report_as_metadata_only(self):
        self.write_report()
        result = reader.get_status()
        self.assertEqual(result["counts"]["reports"], 1)
        self.assertEqual(result["items"][0]["status"], "success")
        self.assertEqual(result["items"][0]["exit_code"], 0)

        rendered = json.dumps(result)
        self.assertNotIn("private output", rendered)
        self.assertNotIn("offline-test", rendered)

    def test_accepts_processed_request_in_processed_directory(self):
        self.processed.mkdir()
        data = valid_request()
        data["status"] = "processed"
        (self.processed / "request-12345678.json").write_text(
            json.dumps(data), encoding="utf-8"
        )

        result = reader.get_status()
        self.assertEqual(result["counts"]["processed"], 1)
        self.assertEqual(result["items"][0]["status"], "processed")

    def test_rejects_wrong_status_for_processed_directory(self):
        self.processed.mkdir()
        data = valid_request()
        (self.processed / "request-12345678.json").write_text(
            json.dumps(data), encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_missing_dispatcher_fields(self):
        data = valid_request()
        del data["contract_version"]
        self.write_request(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_wrong_contract_version(self):
        data = valid_request()
        data["contract_version"] = "other.version"
        self.write_request(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_unsafe_safety_flags(self):
        for field, value in (
            ("approval_required", False),
            ("execution_enabled", True),
            ("publishing_enabled", True),
            ("permitted_cost", 1),
            ("permitted_cost", False),
        ):
            with self.subTest(field=field, value=value):
                data = valid_request()
                data[field] = value
                self.write_request(data)
                with self.assertRaises(ValueError):
                    reader.get_status()
                (self.outbox / "request-12345678.json").unlink()

    def test_rejects_request_id_mismatch(self):
        data = valid_request("different-id")
        self.write_request(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_unsafe_allowed_path(self):
        data = valid_request()
        data["allowed_paths"] = ["../secrets"]
        self.write_request(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_naive_request_timestamp(self):
        data = valid_request()
        data["created_at"] = "2026-12-10T10:00:00"
        self.write_request(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_duplicate_json_keys(self):
        self.outbox.mkdir()
        path = self.outbox / "request-12345678.json"
        path.write_text(
            '{"request_id":"request-12345678","request_id":"other"}',
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_invalid_report_schema(self):
        data = valid_report()
        data["schema_version"] = True
        self.write_report(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_report_status_exit_code_mismatch(self):
        data = valid_report()
        data["exit_code"] = 1
        self.write_report(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_report_with_unknown_fields(self):
        data = valid_report()
        data["extra"] = "unexpected"
        self.write_report(data)
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_invalid_report_filename(self):
        self.reports.mkdir()
        (self.reports / "bad-name.json").write_text(
            json.dumps(valid_report()), encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_symlinked_directory(self):
        real = self.root / "real"
        real.mkdir()
        link = self.root / "linked"
        link.symlink_to(real, target_is_directory=True)

        sources = (
            ("queued", link),
            ("processed", self.processed),
            ("rejected", self.rejected),
            ("reports", self.reports),
        )
        with patch.object(reader, "SOURCES", sources):
            with self.assertRaises(OSError):
                reader.get_status()

    def test_rejects_symlinked_json_entry(self):
        self.outbox.mkdir()
        outside = self.root / "outside.json"
        outside.write_text(json.dumps(valid_request()), encoding="utf-8")
        (self.outbox / "request-12345678.json").symlink_to(outside)

        with self.assertRaises(OSError):
            reader.get_status()

    def test_rejects_malformed_json(self):
        self.outbox.mkdir()
        (self.outbox / "broken.json").write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_non_object_json(self):
        self.outbox.mkdir()
        (self.outbox / "array.json").write_text("[]", encoding="utf-8")
        with self.assertRaises(ValueError):
            reader.get_status()

    def test_rejects_symlink_swap_between_stat_and_open(self):
        self.outbox.mkdir()
        entry = self.outbox / "request-12345678.json"
        entry.write_text(json.dumps(valid_request()), encoding="utf-8")
        outside = self.root / "outside.json"
        outside.write_text(json.dumps(valid_request()), encoding="utf-8")

        original_stat = os.stat
        swapped = False

        def swap_after_stat(path, *args, **kwargs):
            nonlocal swapped
            result = original_stat(path, *args, **kwargs)
            if (
                path == "request-12345678.json"
                and kwargs.get("dir_fd") is not None
                and not swapped
            ):
                fd = kwargs["dir_fd"]
                os.unlink(path, dir_fd=fd)
                os.symlink(outside, path, dir_fd=fd)
                swapped = True
            return result

        with patch.object(reader.os, "stat", side_effect=swap_after_stat):
            with self.assertRaises(OSError):
                reader.get_status()


if __name__ == "__main__":
    unittest.main()
