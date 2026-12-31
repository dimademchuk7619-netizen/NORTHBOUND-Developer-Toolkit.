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
