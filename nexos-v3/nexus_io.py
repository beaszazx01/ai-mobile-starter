"""Crash-safe, symlink-resistant JSON I/O (stdlib only)."""
import contextlib
import fcntl
import json
import os
import secrets
import stat


_DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
_FILE_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
MAX_JSON_BYTES = 1_048_576


def _open_directory(path, create=False):
    """Walk directories from the Termux files anchor without following symlinks."""
    anchor = os.path.abspath(os.path.join(os.path.expanduser("~"), ".."))
    absolute = os.path.abspath(os.fspath(path))

    try:
        relative = os.path.relpath(absolute, anchor)
    except ValueError as exc:
        raise ValueError("directory is outside the Termux files area") from exc

    if relative == os.pardir or relative.startswith(os.pardir + os.sep):
        raise ValueError("directory is outside the Termux files area")

    fd = os.open(anchor, _DIR_FLAGS)
    try:
        if relative == ".":
            return fd

        for part in relative.split(os.sep):
            if part in ("", ".", ".."):
                raise ValueError("unsafe directory component")
            try:
                next_fd = os.open(part, _DIR_FLAGS, dir_fd=fd)
            except FileNotFoundError:
                if not create:
                    raise
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    pass
                next_fd = os.open(part, _DIR_FLAGS, dir_fd=fd)

            os.close(fd)
            fd = next_fd

        return fd
    except BaseException:
        os.close(fd)
        raise


def ensure_safe_directory(path):
    fd = _open_directory(path, create=True)
    os.close(fd)


@contextlib.contextmanager
def file_lock(path):
    """Acquire an exclusive lock without following a lock-file symlink."""
    parent_fd = _open_directory(os.path.dirname(os.path.abspath(os.fspath(path))), create=True)
    fd = None
    try:
        name = os.path.basename(os.fspath(path))
        flags = os.O_RDWR | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(name, flags, 0o600, dir_fd=parent_fd)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("lock path is not a regular file")
        fcntl.flock(fd, fcntl.LOCK_EX)
        with os.fdopen(fd, "a+", encoding="utf-8", closefd=True) as stream:
            fd = None
            yield stream
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent_fd)


def read_json(path):
    """Read bounded JSON from a regular file without following a final symlink."""
    absolute = os.path.abspath(os.fspath(path))
    parent_fd = _open_directory(os.path.dirname(absolute))
    fd = None
    try:
        fd = os.open(os.path.basename(absolute), _FILE_FLAGS, dir_fd=parent_fd)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("JSON path is not a regular file")
        if os.fstat(fd).st_size > MAX_JSON_BYTES:
            raise ValueError("JSON file exceeds maximum size")

        chunks = bytearray()
        while True:
            remaining = MAX_JSON_BYTES + 1 - len(chunks)
            block = os.read(fd, min(65536, remaining))
            if not block:
                break
            chunks.extend(block)
            if len(chunks) > MAX_JSON_BYTES:
                raise ValueError("JSON file exceeds maximum size")

        return json.loads(chunks.decode("utf-8"))
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent_fd)


def append_text(path, text):
    """Append text to a regular file using anchored directories and symlink-safe locks."""
    if not isinstance(text, str):
        raise TypeError("log content must be text")

    absolute = os.path.abspath(os.fspath(path))
    parent = os.path.dirname(absolute)
    name = os.path.basename(absolute)
    if not name:
        raise ValueError("log path must name a file")

    parent_fd = _open_directory(parent, create=True)
    lock_fd = None
    log_fd = None
    try:
        flags = os.O_RDWR | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
        lock_fd = os.open(name + ".lock", flags, 0o600, dir_fd=parent_fd)
        if not stat.S_ISREG(os.fstat(lock_fd).st_mode):
            raise OSError("log lock is not a regular file")
        fcntl.flock(lock_fd, fcntl.LOCK_EX)

        log_fd = os.open(
            name,
            os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0),
            0o600,
            dir_fd=parent_fd,
        )
        if not stat.S_ISREG(os.fstat(log_fd).st_mode):
            raise OSError("log path is not a regular file")

        payload = text.encode("utf-8")
        view = memoryview(payload)
        while view:
            written = os.write(log_fd, view)
            if written <= 0:
                raise OSError("log append made no progress")
            view = view[written:]
        os.fsync(log_fd)
    finally:
        if log_fd is not None:
            os.close(log_fd)
        if lock_fd is not None:
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_UN)
            finally:
                os.close(lock_fd)
        os.close(parent_fd)


def atomic_json_write(path, data):
    """Atomically write JSON using a locked, unpredictable exclusive temp file."""
    absolute = os.path.abspath(os.fspath(path))
    parent = os.path.dirname(absolute)
    name = os.path.basename(absolute)
    parent_fd = _open_directory(parent, create=True)
    lock_fd = None
    temp_name = None
    try:
        lock_name = name + ".lock"
        lock_flags = os.O_RDWR | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
        lock_fd = os.open(lock_name, lock_flags, 0o600, dir_fd=parent_fd)
        if not stat.S_ISREG(os.fstat(lock_fd).st_mode):
            raise OSError("lock path is not a regular file")
        fcntl.flock(lock_fd, fcntl.LOCK_EX)

        try:
            existing = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            existing = None
        if existing is not None and not stat.S_ISREG(existing.st_mode):
            raise OSError("target exists and is not a regular file")

        payload = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
        if len(payload) > MAX_JSON_BYTES:
            raise ValueError("JSON payload exceeds maximum size")
        for _ in range(10):
            candidate = name + "." + secrets.token_hex(16) + ".tmp"
            try:
                temp_fd = os.open(
                    candidate,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
                    0o600,
                    dir_fd=parent_fd,
                )
                temp_name = candidate
                break
            except FileExistsError:
                continue
        else:
            raise FileExistsError("could not allocate a unique temporary file")

        with os.fdopen(temp_fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())

        # Recheck immediately before replacement; never replace a symlink target.
        try:
            existing = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            existing = None
        if existing is not None and not stat.S_ISREG(existing.st_mode):
            raise OSError("target changed to a non-regular file")

        os.rename(temp_name, name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        temp_name = None
        os.fsync(parent_fd)
    finally:
        if temp_name is not None:
            try:
                os.unlink(temp_name, dir_fd=parent_fd)
            except FileNotFoundError:
                pass
        if lock_fd is not None:
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_UN)
            finally:
                os.close(lock_fd)
        os.close(parent_fd)
