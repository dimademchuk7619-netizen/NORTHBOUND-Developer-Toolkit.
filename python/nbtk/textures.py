"""Estimate texture memory from image headers (PNG, JPEG, TGA). Read-only."""
import struct
from pathlib import Path

from .rules import finding
from .scan import iter_files

SUFFIXES = {".png", ".jpg", ".jpeg", ".tga"}


def image_size(path):
    """Return (width, height) read from the file header."""
    with Path(path).open("rb") as stream:
        head = stream.read(24)
        suffix = Path(path).suffix.lower()
        if suffix == ".png":
            if len(head) == 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
                return struct.unpack(">II", head[16:24])
        elif suffix == ".tga":
            if len(head) >= 18 and head[2] in (1, 2, 3, 9, 10, 11):
                return struct.unpack("<HH", head[12:16])
        elif head[:2] == b"\xff\xd8":
            stream.seek(2)
            while True:
                marker = stream.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    break
                while marker[1] == 0xFF:  # fill bytes
                    marker = b"\xff" + stream.read(1)
                    if len(marker) < 2:
                        raise ValueError("Truncated JPEG")
                length = stream.read(2)
                if len(length) < 2 or struct.unpack(">H", length)[0] < 2:
                    break
                size = struct.unpack(">H", length)[0]
                if 0xC0 <= marker[1] <= 0xCF and marker[1] not in (0xC4, 0xC8, 0xCC):
                    data = stream.read(5)
                    if len(data) == 5:
                        height, width = struct.unpack(">HH", data[1:])
                        return width, height
                    break
                stream.seek(size - 2, 1)
    raise ValueError("Unrecognized or truncated image header")


def estimate_bytes(width, height):
    """Uncompressed RGBA8 with a full mip chain: an upper-bound style estimate."""
    total = 0
    while True:
        total += width * height * 4
        if width <= 1 and height <= 1:
            return total
        width, height = max(1, width // 2), max(1, height // 2)


def analyze_textures(root, budget_mb=512, max_size=4096):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    textures, findings, errors, total = [], [], [], 0
    for path in iter_files(root, errors=errors):
        if path.suffix.lower() not in SUFFIXES:
            continue
        name = path.relative_to(root).as_posix()
        try:
            width, height = image_size(path)
            if not width or not height:
                raise ValueError("Zero dimension")
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
            continue
        size = estimate_bytes(width, height)
        total += size
        textures.append({"path": name, "width": width, "height": height, "estimated_bytes": size})
        if max(width, height) > max_size:
            findings.append(finding("warning", "TEXTURE_OVERSIZE", name, f"{width}x{height}"))
        if width & (width - 1) or height & (height - 1):
            findings.append(finding("info", "TEXTURE_NPOT", name, f"{width}x{height}"))
    if total > budget_mb * 1024 * 1024:
        findings.append(finding("warning", "TEXTURE_BUDGET", ".", f"Estimate exceeds {budget_mb} MB"))
    textures.sort(key=lambda t: (-t["estimated_bytes"], t["path"]))
    return {"texture_count": len(textures), "estimated_bytes": total, "budget_mb": budget_mb,
            "textures": textures, "findings": findings, "errors": errors}
