"""Controlled parallel filesystem scanning."""
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .integrity import sha256_file
from .scan import iter_files


def _hash(path):
    try:
        return {"path": str(path), "size": path.stat().st_size, "sha256": sha256_file(path),
                "error": None}
    except OSError as exc:
        return {"path": str(path), "size": 0, "sha256": None, "error": str(exc)}


def scan_parallel(root, workers=0, max_files=0, memory_limit_mb=0):
    """Hash files with bounded threads. workers 0 uses CPU count, max_files 0 is unlimited."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    paths = list(iter_files(root, excluded=frozenset(), errors=[]))
    if memory_limit_mb:
        memory_files = max(1, memory_limit_mb * 1000)
        max_files = min(max_files, memory_files) if max_files else memory_files
    if max_files:
        paths = paths[:max_files]
    count = workers or min(32, (os.cpu_count() or 1) + 4)
    count = max(1, count)
    with ThreadPoolExecutor(max_workers=count) as executor:
        entries = list(executor.map(_hash, paths))
    errors = [e["error"] for e in entries if e["error"]]
    return [{"path": e["path"], "size": e["size"], "sha256": e["sha256"]}
            for e in entries if e["sha256"]] + [{"path": "ERROR", "size": 0,
                                                  "sha256": None, "error": error}
                                                 for error in errors]
