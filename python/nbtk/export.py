"""Export JSON reports to JSON or CSV."""
import csv
import json
from pathlib import Path


def _rows(value, prefix=""):
    if isinstance(value, dict):
        for key in sorted(value):
            yield from _rows(value[key], f"{prefix}.{key}" if prefix else str(key))
    elif isinstance(value, list):
        if not value:
            yield {"path": prefix, "value": "[]"}
        for index, item in enumerate(value):
            yield from _rows(item, f"{prefix}.{index}" if prefix else str(index))
    else:
        yield {"path": prefix, "value": value}


def export_report(report, output, fmt="json"):
    output = Path(output)
    if fmt == "json":
        output.write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    elif fmt == "csv":
        with output.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["path", "value"])
            writer.writeheader()
            writer.writerows(_rows(report))
    else:
        raise ValueError("format must be json or csv")
    return output
