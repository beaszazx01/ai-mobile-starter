import hashlib
import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import backup_restore as br


class BackupRestoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.backup = self.root / "backup"
        self.backup.mkdir()

        for name, content in {
            "AndroidManifest.xml": b"manifest",
            "MainActivity.java": b"activity",
            "root-build.gradle": b"root-gradle",
            "settings.gradle": b"settings",
            "app-build.gradle": b"app-gradle",
        }.items():
            (self.backup / name).write_bytes(content)

    def test_manifest_records_hashes_and_sizes(self):
        manifest = br.create_manifest(self.backup)
        self.assertEqual(manifest["version"], 1)
        self.assertEqual(len(manifest["files"]), 5)

        for item in manifest["files"]:
            source = self.backup / item["backup_path"]
            self.assertEqual(item["size"], source.stat().st_size)
            self.assertEqual(
                item["sha256"],
                hashlib.sha256(source.read_bytes()).hexdigest(),
            )

    def test_manifest_is_saved_and_verifiable(self):
        br.create_manifest(self.backup)
        result = br.verify_backup(self.backup)
        self.assertTrue(result)

    def test_missing_backup_file_is_rejected(self):
        br.create_manifest(self.backup)
        (self.backup / "MainActivity.java").unlink()
        with self.assertRaises((ValueError, FileNotFoundError)):
            br.verify_backup(self.backup)

    def test_corrupted_backup_file_is_rejected(self):
        br.create_manifest(self.backup)
        (self.backup / "MainActivity.java").write_bytes(b"corrupted")
        with self.assertRaises(ValueError):
            br.verify_backup(self.backup)

    def test_restore_recreates_expected_files(self):
        br.create_manifest(self.backup)
        destination = self.root / "restore"
        br.restore_backup(self.backup, destination)

        for item in br.BACKUP_MAPPING:
            restored = destination / item
            original = self.backup / br.BACKUP_MAPPING[item]
            self.assertEqual(restored.read_bytes(), original.read_bytes())

    def test_restore_rejects_corrupt_backup_without_creating_destination(self):
        br.create_manifest(self.backup)
        (self.backup / "MainActivity.java").write_bytes(b"corrupted")
        destination = self.root / "failed-restore"

        with self.assertRaises(ValueError):
            br.restore_backup(self.backup, destination)

        self.assertFalse(destination.exists())

    def test_restore_rejects_missing_backup_without_creating_destination(self):
        br.create_manifest(self.backup)
        (self.backup / "MainActivity.java").unlink()
        destination = self.root / "missing-restore"

        with self.assertRaises(ValueError):
            br.restore_backup(self.backup, destination)

        self.assertFalse(destination.exists())

    def test_restore_refuses_existing_destination(self):
        br.create_manifest(self.backup)
        destination = self.root / "existing"
        destination.mkdir()
        with self.assertRaises((ValueError, FileExistsError)):
            br.restore_backup(self.backup, destination)

    def test_boolean_manifest_version_is_rejected(self):
        br.create_manifest(self.backup)
        manifest_path = self.backup / br.MANIFEST_NAME
        manifest = json.loads(manifest_path.read_text())
        manifest["version"] = True
        manifest_path.write_text(json.dumps(manifest))

        with self.assertRaises(ValueError):
            br.verify_backup(self.backup)

    def test_empty_manifest_is_rejected(self):
        br.create_manifest(self.backup)
        manifest_path = self.backup / br.MANIFEST_NAME
        manifest = json.loads(manifest_path.read_text())
        manifest["files"] = []
        manifest_path.write_text(json.dumps(manifest))

        with self.assertRaises(ValueError):
            br.verify_backup(self.backup)

    def test_manifest_path_traversal_is_rejected(self):
        br.create_manifest(self.backup)
        manifest_path = self.backup / br.MANIFEST_NAME
        manifest = json.loads(manifest_path.read_text())
        manifest["files"][0]["backup_path"] = "../../outside"
        manifest_path.write_text(json.dumps(manifest))

        with self.assertRaises(ValueError):
            br.verify_backup(self.backup)

    def test_symlink_backup_file_is_rejected(self):
        br.create_manifest(self.backup)
        target = self.backup / "MainActivity.java"
        target.unlink()
        outside = self.root / "outside"
        outside.write_bytes(b"outside")
        target.symlink_to(outside)

        with self.assertRaises(ValueError):
            br.verify_backup(self.backup)


if __name__ == "__main__":
    unittest.main()
