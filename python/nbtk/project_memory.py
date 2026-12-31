"""Local Project Memory JSON storage."""
import json
from pathlib import Path
from typing import Any


def memory_path(project: str) -> Path:
    return Path(project)/".northbound"/"project-memory.json"


def load_memory(project: str) -> dict[str,Any]:
    path=memory_path(project)
    if not path.exists(): return {"schema":1,"notes":[],"decisions":[],"context":[]}
    data=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data,dict): raise ValueError("Invalid Project Memory")
    return data


def save_memory(project: str, memory: dict[str,Any]) -> Path:
    path=memory_path(project); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(memory,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    return path
