"""Read-only filesystem traversal."""
import os
from pathlib import Path
GENERATED = frozenset({".git", "Intermediate", "DerivedDataCache", "Saved", "Binaries", "__pycache__"})
def iter_files(root, excluded=GENERATED, errors=None):
    def on_error(exc):
        if errors is not None:
            errors.append(str(exc))
    for base, dirs, files in os.walk(root, onerror=on_error):
        dirs[:] = sorted(d for d in dirs if d not in excluded and not Path(base,d).is_symlink())
        for name in sorted(files):
            path = Path(base,name)
            if path.is_file() and not path.is_symlink():
                yield path
