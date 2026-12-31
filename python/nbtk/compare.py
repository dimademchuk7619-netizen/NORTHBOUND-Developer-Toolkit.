"""Compare two JSON reports without modifying inputs."""
import json
from pathlib import Path


def compare(before, after):
    changes, added, removed = [], [], []

    def walk(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict):
            removed.extend(path + [k] for k in sorted(a.keys() - b.keys()))
            added.extend(path + [k] for k in sorted(b.keys() - a.keys()))
            for key in sorted(a.keys() & b.keys()):
                walk(a[key], b[key], path + [key])
        elif isinstance(a, list) and isinstance(b, list):
            removed.extend(path + [i] for i in range(len(b), len(a)))
            added.extend(path + [i] for i in range(len(a), len(b)))
            for index, (x, y) in enumerate(zip(a, b)):
                walk(x, y, path + [index])
        elif type(a) in (int, float) and type(b) in (int, float) and a != b:
            changes.append({"path": path, "before": a, "after": b, "delta": b - a})

    walk(before, after, [])
    return {"changes": changes, "added": added, "removed": removed, "errors": []}


def compare_files(before: Path, after: Path):
    return compare(json.loads(before.read_text(encoding="utf-8-sig")),
                   json.loads(after.read_text(encoding="utf-8-sig")))
