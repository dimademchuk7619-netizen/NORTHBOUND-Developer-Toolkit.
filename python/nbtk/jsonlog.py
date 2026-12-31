"""Structured JSON Lines logging."""
import json
from datetime import datetime, timezone
from pathlib import Path


def emit(path, event, **fields):
    if not path:
        return
    record = {"timestamp": datetime.now(timezone.utc).isoformat(), "event": event}
    record.update(fields)
    with Path(path).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=True, sort_keys=True) + "\n")
