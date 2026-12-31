"""Path safety rules shared by backup, verification and restore."""
import os
import re

_UNSAFE = re.compile(r'[<>:"\\|?*\x00-\x1f]')
_RESERVED = re.compile(r"(?i)^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$")


def safe_parts(name):
    """Return the components of a relative POSIX path, or raise ValueError."""
    if not isinstance(name, str) or not name:
        raise ValueError("Unsafe manifest path: empty or not a string")
    parts = name.split("/")
    for part in parts:
        if (not part or part in (".", "..") or part.endswith((" ", "."))
                or _UNSAFE.search(part)
                or (os.name == "nt" and _RESERVED.match(part))):
            raise ValueError("Unsafe manifest path: " + repr(name))
    return parts
