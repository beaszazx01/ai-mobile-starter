"""Offline backup verification and safe temporary restore for Nexos Aethel."""
import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath

MANIFEST_NAME = "backup-manifest.json"

# Destination path -> filename inside the original baseline backup.
BACKUP_MAPPING = {
    "app/src/main/AndroidManifest.xml": "AndroidManifest.xml",
    "app/src/main/java/com/example/aimobilestarter/MainActivity.java": "MainActivity.java",
    "build.gradle": "root-build.gradle",
    "settings.gradle": "settings.gradle",
    "app/build.gradle": "app-build.gradle",
}

_HASH_RE = re.compile(r"^[0-9a-f]{64}$")


def _digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_relative_path(value):
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError("invalid backup path")

    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError("unsafe backup path")
    if path.as_posix() != value:
        raise ValueError("non-canonical backup path")
    return path


def _check_tree(root):
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("symlinks are not allowed in backups")
        if not path.is_dir() and not path.is_file():
            raise ValueError("unsupported backup filesystem entry")


def create_manifest(backup_dir):
    root = Path(backup_dir)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("backup directory is missing or unsafe")

    manifest_path = root / MANIFEST_NAME
    if manifest_path.exists() or manifest_path.is_symlink():
        raise FileExistsError("backup manifest already exists")

    _check_tree(root)
    files = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if relative == MANIFEST_NAME:
            continue
        files.append({
            "backup_path": relative,
            "size": path.stat().st_size,
            "sha256": _digest(path),
        })

    if not files:
        raise ValueError("backup contains no files")

    manifest = {"version": 1, "files": files}
    fd, temporary = tempfile.mkstemp(prefix=".manifest-", dir=str(root))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(manifest, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, manifest_path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

    return manifest


def verify_backup(backup_dir):
    root = Path(backup_dir)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("backup directory is missing or unsafe")

    _check_tree(root)
    manifest_path = root / MANIFEST_NAME
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError("backup manifest is missing or unsafe")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("backup manifest is unreadable") from exc

    if not isinstance(manifest, dict) or set(manifest) != {"version", "files"}:
        raise ValueError("invalid backup manifest structure")
    if type(manifest["version"]) is not int or manifest["version"] != 1:
        raise ValueError("unsupported backup manifest")
    if not isinstance(manifest["files"], list):
        raise ValueError("unsupported backup manifest")

    expected = set()
    for item in manifest["files"]:
        if not isinstance(item, dict) or set(item) != {
            "backup_path", "size", "sha256"
        }:
            raise ValueError("invalid manifest file entry")

        relative = _safe_relative_path(item["backup_path"])
        name = relative.as_posix()
        if name == MANIFEST_NAME or name in expected:
            raise ValueError("duplicate or reserved backup path")
        expected.add(name)

        size = item["size"]
        digest = item["sha256"]
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ValueError("invalid backup file size")
        if not isinstance(digest, str) or not _HASH_RE.fullmatch(digest):
            raise ValueError("invalid backup checksum")

        candidate = root.joinpath(*relative.parts)
        if candidate.is_symlink() or not candidate.is_file():
            raise ValueError("backup file is missing or unsafe")
        if candidate.stat().st_size != size or _digest(candidate) != digest:
            raise ValueError("backup checksum or size mismatch")

    actual = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and path != manifest_path
    }
    if actual != expected:
        raise ValueError("backup file list does not match manifest")

    return True


def restore_backup(backup_dir, destination):
    root = Path(backup_dir)
    verify_backup(root)

    target = Path(destination)
    if target.exists() or target.is_symlink():
        raise FileExistsError("restore destination already exists")

    # Restore only the fixed allowlist, never paths supplied by the manifest.
    for relative, backup_name in BACKUP_MAPPING.items():
        _safe_relative_path(relative)
        _safe_relative_path(backup_name)
        source = root / backup_name
        if source.is_symlink() or not source.is_file():
            raise ValueError("required restore file is missing or unsafe")

    parent = target.parent
    parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".nexos-restore-", dir=str(parent)))

    try:
        for relative, backup_name in BACKUP_MAPPING.items():
            output = staging.joinpath(*_safe_relative_path(relative).parts)
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / backup_name, output)

        if target.exists() or target.is_symlink():
            raise FileExistsError("restore destination appeared during restore")
        os.rename(staging, target)
    finally:
        if staging.exists():
            shutil.rmtree(staging)

    return target
