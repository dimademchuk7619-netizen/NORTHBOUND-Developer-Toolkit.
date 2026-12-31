"""Create a non-overwriting backup of a quiescent project."""
import json
import shutil
from pathlib import Path
from .integrity import sha256_file

def backup(source, destination):
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve()
    if not source.is_dir() or destination.is_relative_to(source):
        raise ValueError("Backup must be outside the source directory")
    destination.mkdir(parents=False, exist_ok=False)
    payload = destination / "files"
    payload.mkdir()
    entries = []
    for path in sorted(source.rglob("*")):
        if path.is_symlink():
            raise ValueError("Symbolic links are not supported")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError("Unsupported file type")
        relative = path.relative_to(source)
        target = payload / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        before = sha256_file(path)
        with path.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst, 1024 * 1024)
        if sha256_file(target) != before or sha256_file(path) != before:
            raise OSError("File changed during backup: " + str(relative))
        entries.append({"path": relative.as_posix(), "sha256": before, "size": target.stat().st_size})
    manifest = {"version": 1, "files": entries}
    with (destination / "manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2)
    return manifest
