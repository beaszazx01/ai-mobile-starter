import json
import multiprocessing
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_io import (
    _open_directory,
    MAX_JSON_BYTES,
    append_text,
    atomic_json_write,
    ensure_safe_directory,
    file_lock,
    read_json,
)




def _append_worker(path, worker_id, count):
    for sequence in range(count):
        append_text(path, f"{worker_id}:{sequence}\n")

class NexusIOSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_open_directory_rejects_outside_anchor(self):
        with self.assertRaises(ValueError):
            _open_directory("/etc")

    def test_open_directory_rejects_symlink_component(self):
        real = self.root / "real"
        real.mkdir()
        link = self.root / "link"
        link.symlink_to(real, target_is_directory=True)

        with self.assertRaises(OSError):
            _open_directory(link / "child")

    def test_ensure_safe_directory_creates_nested_path(self):
        target = self.root / "one" / "two"
        ensure_safe_directory(target)
        self.assertTrue(target.is_dir())

    def test_ensure_safe_directory_rejects_outside_anchor(self):
        with self.assertRaises(ValueError):
            ensure_safe_directory("/etc/nexos-test")

    def test_ensure_safe_directory_rejects_symlink(self):
        real = self.root / "real"
        real.mkdir()
        link = self.root / "link"
        link.symlink_to(real, target_is_directory=True)

        with self.assertRaises(OSError):
            ensure_safe_directory(link / "child")

    def test_read_json_reads_regular_file(self):
        target = self.root / "data.json"
        target.write_text('{"safe": true}', encoding="utf-8")

        self.assertEqual(read_json(target), {"safe": True})

    def test_read_json_rejects_symlink(self):
        outside = self.root / "outside.json"
        outside.write_text('{"original": true}', encoding="utf-8")
        link = self.root / "link.json"
        link.symlink_to(outside)

        with self.assertRaises(OSError):
            read_json(link)

        self.assertEqual(
            outside.read_text(encoding="utf-8"),
            '{"original": true}',
        )

    def test_read_json_rejects_directory(self):
        directory = self.root / "directory"
        directory.mkdir()

        with self.assertRaises(OSError):
            read_json(directory)

    def test_read_json_rejects_malformed_json(self):
        target = self.root / "broken.json"
        target.write_text("{invalid", encoding="utf-8")

        with self.assertRaises(json.JSONDecodeError):
            read_json(target)

    def test_read_json_rejects_oversized_file(self):
        target = self.root / "large.json"
        target.write_bytes(b" " * (MAX_JSON_BYTES + 1))

        with self.assertRaises(ValueError):
            read_json(target)

    def test_atomic_writer_rejects_oversized_payload(self):
        target = self.root / "large.json"

        with self.assertRaises(ValueError):
            atomic_json_write(target, {"data": "x" * MAX_JSON_BYTES})

        self.assertFalse(target.exists())
        self.assertEqual(list(self.root.glob("large.json.*.tmp")), [])

    def test_append_text_appends_to_regular_file(self):
        target = self.root / "dispatcher.log"

        append_text(target, "first\n")
        append_text(target, "second\n")

        self.assertEqual(
            target.read_text(encoding="utf-8"),
            "first\nsecond\n",
        )
        self.assertTrue(stat.S_ISREG(target.stat().st_mode))

    def test_append_text_is_safe_across_processes(self):
        target = self.root / "concurrent.log"
        worker_count = 4
        writes_per_worker = 25

        processes = [
            multiprocessing.Process(
                target=_append_worker,
                args=(str(target), worker_id, writes_per_worker),
            )
            for worker_id in range(worker_count)
        ]

        try:
            for process in processes:
                process.start()

            for process in processes:
                process.join(timeout=60)

            alive = [process for process in processes if process.is_alive()]
            for process in alive:
                process.terminate()
            for process in alive:
                process.join()

            self.assertFalse(alive, "append workers timed out")
            self.assertEqual(
                [process.exitcode for process in processes],
                [0] * worker_count,
            )

            lines = target.read_text(encoding="utf-8").splitlines()
            expected = {
                f"{worker_id}:{sequence}"
                for worker_id in range(worker_count)
                for sequence in range(writes_per_worker)
            }

            self.assertEqual(len(lines), worker_count * writes_per_worker)
            self.assertEqual(len(set(lines)), len(lines))
            self.assertEqual(set(lines), expected)
        finally:
            for process in processes:
                if process.is_alive():
                    process.terminate()
                    process.join()

    def test_append_text_rejects_symlink(self):
        outside = self.root / "outside.log"
        outside.write_text("ORIGINAL", encoding="utf-8")
        link = self.root / "dispatcher.log"
        link.symlink_to(outside)

        with self.assertRaises(OSError):
            append_text(link, "ATTACK\n")

        self.assertEqual(outside.read_text(encoding="utf-8"), "ORIGINAL")
        self.assertTrue(link.is_symlink())

    def test_file_lock_creates_regular_lock_file(self):
        target = self.root / "dispatcher.lock"

        with file_lock(target) as stream:
            stream.write("locked")

        self.assertTrue(target.is_file())
        self.assertTrue(stat.S_ISREG(target.stat().st_mode))

    def test_file_lock_rejects_symlink(self):
        outside = self.root / "outside.lock"
        outside.write_text("ORIGINAL", encoding="utf-8")
        link = self.root / "link.lock"
        link.symlink_to(outside)

        with self.assertRaises(OSError):
            with file_lock(link):
                pass

        self.assertEqual(outside.read_text(encoding="utf-8"), "ORIGINAL")

    def test_file_lock_rejects_directory(self):
        directory = self.root / "directory.lock"
        directory.mkdir()

        with self.assertRaises(OSError):
            with file_lock(directory):
                pass

    def test_atomic_writer_creates_json(self):
        target = self.root / "data.json"

        atomic_json_write(target, {"safe": True})

        self.assertEqual(read_json(target), {"safe": True})

    def test_atomic_writer_replaces_regular_file(self):
        target = self.root / "data.json"
        target.write_text('{"old": true}', encoding="utf-8")

        atomic_json_write(target, {"new": True})

        self.assertEqual(read_json(target), {"new": True})

    def test_atomic_writer_rejects_symlinked_lock_file(self):
        target = self.root / "data.json"
        outside = self.root / "outside.lock"
        outside.write_text("ORIGINAL", encoding="utf-8")
        lock = Path(str(target) + ".lock")
        lock.symlink_to(outside)

        with self.assertRaises(OSError):
            atomic_json_write(target, {"safe": True})

        self.assertEqual(
            outside.read_text(encoding="utf-8"),
            "ORIGINAL",
        )
        self.assertFalse(target.exists())

    def test_atomic_writer_rejects_symlink_target(self):
        outside = self.root / "outside.json"
        outside.write_text("ORIGINAL", encoding="utf-8")
        target = self.root / "data.json"
        target.symlink_to(outside)

        with self.assertRaises(OSError):
            atomic_json_write(target, {"safe": True})

        self.assertEqual(outside.read_text(encoding="utf-8"), "ORIGINAL")
        self.assertTrue(target.is_symlink())

    def test_atomic_writer_rejects_directory_target(self):
        target = self.root / "data.json"
        target.mkdir()

        with self.assertRaises(OSError):
            atomic_json_write(target, {"safe": True})

        self.assertTrue(target.is_dir())

    def test_atomic_writer_rejects_symlinked_parent(self):
        real = self.root / "real"
        real.mkdir()
        link = self.root / "link"
        link.symlink_to(real, target_is_directory=True)

        with self.assertRaises(OSError):
            atomic_json_write(link / "data.json", {"safe": True})

        self.assertFalse((real / "data.json").exists())

    def test_atomic_writer_rejects_temp_symlink_collision(self):
        target = self.root / "data.json"
        outside = self.root / "outside"
        outside.write_text("ORIGINAL", encoding="utf-8")

        candidate = self.root / ("data.json." + "a" * 32 + ".tmp")
        candidate.symlink_to(outside)

        with patch("nexus_io.secrets.token_hex", return_value="a" * 32):
            with self.assertRaises(FileExistsError):
                atomic_json_write(target, {"safe": True})

        self.assertEqual(outside.read_text(encoding="utf-8"), "ORIGINAL")
        self.assertTrue(candidate.is_symlink())
        self.assertFalse(target.exists())

    def test_atomic_writer_cleans_temp_after_rename_failure(self):
        target = self.root / "data.json"

        with patch("nexus_io.os.rename", side_effect=OSError("simulated failure")):
            with self.assertRaises(OSError):
                atomic_json_write(target, {"safe": True})

        self.assertFalse(target.exists())
        self.assertEqual(list(self.root.glob("data.json.*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
