"""Asset inventory and byte-identical duplicate detection. Read-only."""
import os
from collections import defaultdict
from pathlib import Path

from .integrity import sha256_file
from .scan import iter_files


def find_duplicates(root, errors=None):
    """Group identical files. Unreadable entries raise unless errors is a list."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    sizes = defaultdict(list)
    for path in iter_files(root, excluded=frozenset(), errors=errors):
        try:
            sizes[os.stat(path).st_size].append(path)
        except OSError as exc:
            if errors is None:
                raise
            errors.append(str(exc))
    result = []
    for size, paths in sorted(sizes.items()):
        if len(paths) < 2:
            continue
        hashes = defaultdict(list)
        for path in paths:
            try:
                hashes[sha256_file(path)].append(path.relative_to(root).as_posix())
            except OSError as exc:
                if errors is None:
                    raise
                errors.append(str(exc))
        for sha, names in sorted(hashes.items()):
            if len(names) > 1:
                result.append({"sha256": sha, "bytes_per_file": size, "files": sorted(names)})
    return result


def inventory(root, errors=None):
    """Build a read-only asset inventory grouped by extension and category."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    categories = {
        "texture": {".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".exr"},
        "audio": {".wav", ".mp3", ".ogg", ".flac"},
        "model": {".fbx", ".obj", ".gltf", ".glb", ".blend"},
        "unreal": {".uasset", ".umap", ".uproject"},
        "document": {".md", ".txt", ".json", ".csv", ".toml"},
    }
    counts, bytes_by_category, extensions = {}, {}, {}
    for path in iter_files(root, excluded=frozenset(), errors=errors):
        try:
            size = path.stat().st_size
        except OSError as exc:
            if errors is None:
                raise
            errors.append(str(exc))
            continue
        ext = path.suffix.lower() or "(none)"
        extensions[ext] = extensions.get(ext, 0) + 1
        category = next((name for name, suffixes in categories.items() if ext in suffixes), "other")
        counts[category] = counts.get(category, 0) + 1
        bytes_by_category[category] = bytes_by_category.get(category, 0) + size
    return {"file_count": sum(counts.values()), "categories": counts,
            "bytes_by_category": bytes_by_category, "extensions": dict(sorted(extensions.items()))}
