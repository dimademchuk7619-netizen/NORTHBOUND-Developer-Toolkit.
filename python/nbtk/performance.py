"""Reproducible sequential/parallel scan measurements."""
import os
import time
import tracemalloc
from pathlib import Path

from .integrity import sha256_file
from .parallel import scan_parallel


def _measure(function):
    tracemalloc.start()
    start = time.perf_counter()
    result = function()
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return elapsed, peak, result


def measure_scan(root, workers=4, repeats=3):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    files = [p for p in root.rglob("*") if p.is_file() and not p.is_symlink()]
    if type(repeats) is not int or repeats < 1:
        raise ValueError("repeats must be a positive integer")
    sequential, parallel = [], []
    for _ in range(repeats):
        elapsed, peak, _ = _measure(lambda: [sha256_file(p) for p in files])
        sequential.append({"seconds": elapsed, "peak_bytes": peak})
        elapsed, peak, _ = _measure(lambda: scan_parallel(root, workers=workers))
        parallel.append({"seconds": elapsed, "peak_bytes": peak})
    return {"files": len(files), "workers": workers, "repeats": repeats,
            "machine": {"cpu_count": os.cpu_count(), "platform": os.name},
            "sequential": sequential,
            "parallel": parallel,
            "measurement_policy": "real local elapsed-time and tracemalloc samples"}
