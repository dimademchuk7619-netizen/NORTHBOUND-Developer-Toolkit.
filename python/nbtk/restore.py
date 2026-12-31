"""Restore a trusted backup into a new directory."""
import json
import re
import shutil
from pathlib import Path, PurePosixPath
from .integrity import sha256_file

def restore(backup_dir, destination):
    root = Path(backup_dir).resolve(strict=True)
    dest = Path(destination).resolve()
    if dest.is_relative_to(root) or root.is_relative_to(dest):
        raise ValueError("Restore destination must be separate from backup")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest["version"] != 1:
        raise ValueError("Unsupported manifest version")
    entries = []
    seen = set()
    for entry in manifest["files"]:
        name = entry["path"]
        rel = PurePosixPath(name)
        if not name or rel.is_absolute() or any(p in ("..", ".") for p in name.split("/")) or any(not p or p.endswith((" ", ".")) or re.search(r'[<>:"\\|?*\x00-\x1f]', p) for p in name.split("/")):
            raise ValueError("Unsafe manifest path")
        if name.casefold() in seen:
            raise ValueError("Duplicate manifest path")
        seen.add(name.casefold())
        src = root / "files" / Path(*rel.parts)
        if any(p.is_symlink() for p in (src, *src.parents) if p != root and p.is_relative_to(root)):
            raise ValueError("Symbolic links are not supported")
        if not src.resolve().is_relative_to(root / "files") or not src.is_file():
            raise ValueError("Invalid backup file")
        if src.stat().st_size != entry["size"] or sha256_file(src) != entry["sha256"]:
            raise ValueError("Backup integrity check failed: " + name)
        entries.append((src, rel, entry["sha256"]))
    dest.mkdir(exist_ok=False)
    for src, rel, digest in entries:
        target = dest.joinpath(*rel.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        with src.open("rb") as inp, target.open("xb") as out:
            shutil.copyfileobj(inp, out, 1024 * 1024)
        if sha256_file(target) != digest:
            raise OSError("Restored file integrity check failed")
    return {"restored": len(entries), "destination": str(dest)}
