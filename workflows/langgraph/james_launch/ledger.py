"""Append-only JSONL ledger with a file lock (packs/ledger/.lock)."""
from __future__ import annotations

import contextlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from . import packs_out

NAMES = ("applied", "touches", "replies", "interviews", "runs", "contacts")


def ledger_dir(base: Path | None = None) -> Path:
    return base or (packs_out() / "ledger")


STALE_SECONDS = 5.0


def _lock_posix(fh):
    import fcntl
    fcntl.flock(fh, fcntl.LOCK_EX)
    return lambda: fcntl.flock(fh, fcntl.LOCK_UN)


def _lock_msvcrt(fh):
    import msvcrt  # type: ignore
    fh.seek(0)
    while True:
        try:
            msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
            break
        except OSError:
            time.sleep(0.05)

    def unlock():
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    return unlock


def _lock_spin(d: Path):
    """O_CREAT|O_EXCL lockfile spinlock; a lockfile older than STALE_SECONDS is removed."""
    lf = d / ".lock.excl"
    while True:
        try:
            fd = os.open(str(lf), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            break
        except FileExistsError:
            try:
                if time.time() - lf.stat().st_mtime > STALE_SECONDS:
                    lf.unlink(missing_ok=True)
                    continue
            except FileNotFoundError:
                continue
            time.sleep(0.05)
    return lambda: lf.unlink(missing_ok=True)


@contextlib.contextmanager
def locked(d: Path):
    """Cross-platform: fcntl on POSIX, msvcrt on win32, lockfile spinlock fallback."""
    d.mkdir(parents=True, exist_ok=True)
    with open(d / ".lock", "a+") as fh:
        if sys.platform == "win32":
            try:
                unlock = _lock_msvcrt(fh)
            except ImportError:
                unlock = _lock_spin(d)
        else:
            unlock = _lock_posix(fh)
        try:
            yield
        finally:
            unlock()


def append(name: str, row: dict, base: Path | None = None) -> dict:
    if name not in NAMES:
        raise ValueError(f"unknown ledger {name}")
    d = ledger_dir(base)
    row = {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "run_id": "", "role_id": "", "company": "",
           "type": "", "value": {}, "note": "", **row}
    with locked(d):
        with open(d / f"{name}.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    return row


def read(name: str, base: Path | None = None) -> list[dict]:
    p = ledger_dir(base) / f"{name}.jsonl"
    if not p.is_file():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out
