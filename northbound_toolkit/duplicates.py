"""Report byte-identical files without modifying them."""
import argparse
import hashlib
import json
from pathlib import Path
from collections import defaultdict

def find_duplicates(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    sizes = defaultdict(list)
    for p in root.rglob("*"):
        if not p.is_symlink() and p.is_file():
            sizes[p.stat().st_size].append(p)
    result = []
    for size, paths in sorted(sizes.items()):
        if len(paths) < 2:
            continue
        hashes = defaultdict(list)
        for p in paths:
            digest = hashlib.sha256()
            with p.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            hashes[digest.hexdigest()].append(p.relative_to(root).as_posix())
        for sha, names in sorted(hashes.items()):
            if len(names) > 1:
                result.append({"sha256": sha, "bytes_per_file": size, "files": sorted(names)})
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    args = parser.parse_args()
    print(json.dumps(find_duplicates(args.directory), indent=2))

if __name__ == "__main__":
    main()
