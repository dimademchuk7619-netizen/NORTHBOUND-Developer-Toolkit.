"""Compare numeric fields in two JSON reports without modifying inputs."""
import json
from pathlib import Path

def compare(before, after):
    changes = []
    def walk(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(a.keys() & b.keys()):
                walk(a[key], b[key], path + [key])
        elif type(a) in (int, float) and type(b) in (int, float) and a != b:
            changes.append({'path': path, 'before': a, 'after': b, 'delta': b-a})
    walk(before, after, [])
    return {'changes': changes, 'errors': []}

def compare_files(before: Path, after: Path):
    return compare(json.loads(before.read_text(encoding='utf-8')), json.loads(after.read_text(encoding='utf-8')))
