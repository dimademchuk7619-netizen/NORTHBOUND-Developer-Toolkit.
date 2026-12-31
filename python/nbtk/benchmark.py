"""Real local benchmark measurements. No performance claims are inferred."""
import hashlib
import os
import time
from pathlib import Path

from .integrity import sha256_file
from .parallel import scan_parallel


def benchmark(root, repeats=3, workers=0):
    """Measure SHA-256 and parallel scan elapsed time on the current machine."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    if type(repeats) is not int or repeats < 1:
        raise ValueError("repeats must be a positive integer")
    files = [p for p in root.rglob("*") if p.is_file() and not p.is_symlink()]
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        for path in files:
            sha256_file(path)
        times.append(time.perf_counter() - start)
    scan_times = []
    for _ in range(repeats):
        start = time.perf_counter()
        scan_parallel(root, workers=workers)
        scan_times.append(time.perf_counter() - start)
    return {"machine": {"cpu_count": os.cpu_count(), "platform": os.name},
            "files": len(files), "repeats": repeats, "workers": workers or 0,
            "sha256_seconds": {"samples": times, "minimum": min(times),
                               "average": sum(times) / len(times)},
            "parallel_scan_seconds": {"samples": scan_times, "minimum": min(scan_times),
                                      "average": sum(scan_times) / len(scan_times)},
            "measurement_policy": "real local elapsed-time samples; no cross-machine claim"}
