"""Preview, confirm and backup before applying code changes."""
import difflib
import shutil
from datetime import datetime,timezone
from pathlib import Path

from .backup import backup


def preview_change(before: str, after: str, path: str) -> str:
    return "".join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),
                                        fromfile=path,tofile=path))


def apply_change(project: str, path: str, after: str, confirmed: bool) -> dict[str,str]:
    if not confirmed: raise PermissionError("User confirmation required")
    root=Path(project).resolve(strict=True)
    target=(root/path).resolve()
    if root not in target.parents and target != root: raise ValueError("Path outside project")
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dir=root.parent/(root.name+"-northbound-backup-"+stamp)
    backup(root,backup_dir)
    before=target.read_text(encoding="utf-8") if target.exists() else ""
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(after,encoding="utf-8")
    return {"backup":str(backup_dir),"path":str(target),"preview":preview_change(before,after,path)}
