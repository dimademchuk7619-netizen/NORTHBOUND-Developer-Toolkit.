"""Restore a verified backup into a new directory."""
from pathlib import Path

from .backup import copy_checked, load_manifest, staged_directory, verify


def restore(backup_dir, destination):
    root = Path(backup_dir).resolve(strict=True)
    dest = Path(destination).resolve()
    if dest.is_relative_to(root) or root.is_relative_to(dest):
        raise ValueError("Restore destination must be separate from backup")
    manifest = load_manifest(root)
    # Unlisted extra files are never copied, so they do not block a restore.
    bad = [p for p in verify(root)["problems"] if p["problem"] != "unlisted"]
    if bad:
        raise ValueError("Backup integrity check failed: "
                         + ", ".join(f"{p['path']} ({p['problem']})" for p in bad[:10]))
    with staged_directory(dest) as staging:
        for name in manifest.get("directories", []):
            (staging / name).mkdir(parents=True, exist_ok=True)
        for entry in manifest["files"]:
            copy_checked(root / "files" / entry["path"], staging / entry["path"], entry["sha256"])
    return {"restored": len(manifest["files"]), "destination": str(dest)}
