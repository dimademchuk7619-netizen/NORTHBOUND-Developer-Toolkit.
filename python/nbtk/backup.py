"""Create and verify non-overwriting backups of a quiescent project."""
import json
import os
import shutil
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .integrity import sha256_file
from .paths import safe_parts

MANIFEST = "manifest.json"
VERSION = 1  # new keys are optional, so version 1 readers keep working


def _walk_error(exc):
    raise exc


def walk_strict(root):
    """Yield (path, is_dir); fail on links, special files and unreadable folders."""
    for base, dirs, files in os.walk(root, onerror=_walk_error):
        dirs.sort()
        for name in dirs + sorted(files):
            path = Path(base, name)
            # The resolve() comparison also rejects Windows junctions.
            if path.is_symlink() or path.resolve() != path:
                raise ValueError(f"Symbolic links and junctions are not supported: {path}")
            if path.is_dir():
                yield path, True
            elif path.is_file():
                yield path, False
            else:
                raise ValueError(f"Unsupported file type: {path}")


@contextmanager
def staged_directory(destination):
    """Build into a sibling temporary folder and publish it only on success."""
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Destination already exists: {destination}")
    staging = destination.with_name(f".{destination.name}.partial-{uuid.uuid4().hex[:8]}")
    staging.mkdir()
    try:
        yield staging
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(f"Destination appeared during operation: {destination}")
        os.rename(staging, destination)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


def copy_checked(source, target, digest):
    """Copy to a new file and confirm the written bytes match the digest."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as src, target.open("xb") as dst:
        shutil.copyfileobj(src, dst, 1024 * 1024)
    if sha256_file(target) != digest:
        raise OSError(f"Integrity check failed after copying: {source}")


def backup(source, destination):
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve()
    if not source.is_dir() or destination.is_relative_to(source):
        raise ValueError("Backup must be outside the source directory")
    entries, directories, seen = [], [], set()
    with staged_directory(destination) as staging:
        payload = staging / "files"
        payload.mkdir()
        for path, is_dir in walk_strict(source):
            name = path.relative_to(source).as_posix()
            safe_parts(name)  # never create a backup that cannot be restored
            if name.casefold() in seen:
                raise ValueError("Names differ only by case: " + name)
            seen.add(name.casefold())
            if is_dir:
                directories.append(name)
                (payload / name).mkdir(parents=True, exist_ok=True)
                continue
            digest = sha256_file(path)
            copy_checked(path, payload / name, digest)
            if sha256_file(path) != digest:
                raise OSError("File changed during backup: " + name)
            entries.append({"path": name, "sha256": digest, "size": (payload / name).stat().st_size})
        manifest = {
            "version": VERSION,
            "tool_version": __version__,
            "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "files": entries,
            "directories": directories,
        }
        with (staging / MANIFEST).open("x", encoding="utf-8") as stream:
            json.dump(manifest, stream, indent=2)
    return manifest


def load_manifest(root):
    """Read and validate the manifest structure (not the file contents)."""
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or type(manifest.get("version")) is not int:
        raise ValueError("Invalid manifest")
    if manifest["version"] != VERSION:
        raise ValueError(f"Unsupported manifest version: {manifest['version']}")
    files, directories = manifest.get("files"), manifest.get("directories", [])
    if not isinstance(files, list) or not isinstance(directories, list):
        raise ValueError("Invalid manifest: files and directories must be lists")
    seen = set()
    for entry in files:
        if not (isinstance(entry, dict) and isinstance(entry.get("sha256"), str)
                and type(entry.get("size")) is int):
            raise ValueError("Invalid manifest entry")
        if not isinstance(entry.get("path"), str) or not isinstance(entry.get("sha256"), str):
            raise ValueError("Invalid manifest entry")
        if len(entry["sha256"]) != 64 or any(c not in "0123456789abcdefABCDEF" for c in entry["sha256"]):
            raise ValueError("Invalid SHA-256 in manifest")
        entry["sha256"] = entry["sha256"].lower()
        if entry["size"] < 0:
            raise ValueError("Invalid manifest size")
        safe_parts(entry["path"])
        if entry["path"].casefold() in seen:
            raise ValueError("Duplicate manifest path: " + entry["path"])
        seen.add(entry["path"].casefold())
    for name in directories:
        if not isinstance(name, str):
            raise ValueError("Invalid manifest directory")
        safe_parts(name)
        if name.casefold() in seen:
            raise ValueError("Duplicate manifest directory: " + name)
        seen.add(name.casefold())
    return manifest


def verify(backup_dir):
    """Check every file of a backup. Returns a report listing all problems."""
    root = Path(backup_dir).resolve(strict=True)
    manifest = load_manifest(root)
    payload = root / "files"
    if payload.is_symlink() or not payload.is_dir():
        raise ValueError("Invalid backup: files folder is missing or is a link")
    problems, listed = [], set()
    for entry in manifest["files"]:
        name = entry["path"]
        listed.add(name)
        path = payload / name
        if path.resolve() != path:
            problems.append({"path": name, "problem": "link"})
        elif not path.is_file():
            problems.append({"path": name, "problem": "missing"})
        elif path.stat().st_size != entry["size"] or sha256_file(path) != entry["sha256"]:
            problems.append({"path": name, "problem": "corrupted"})
    for path, is_dir in walk_strict(payload):
        name = path.relative_to(payload).as_posix()
        if not is_dir and name not in listed:
            problems.append({"path": name, "problem": "unlisted"})
    return {"ok": not problems, "file_count": len(listed), "problems": problems}
