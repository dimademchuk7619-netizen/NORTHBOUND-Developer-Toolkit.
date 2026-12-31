"""Small JSON cache for deterministic analysis results."""
import json
import os
from pathlib import Path


class JsonCache:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def _path(self, key):
        import hashlib
        digest = hashlib.sha256(key.encode()).hexdigest()
        return self.directory / (digest + ".json")

    def get(self, key):
        path = self._path(key)
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    def set(self, key, value):
        path = self._path(key)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(value, ensure_ascii=True, sort_keys=True), encoding="utf-8")
        os.replace(tmp, path)
