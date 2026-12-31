"""Read-only file integrity primitives."""
import hashlib
import hmac
from pathlib import Path

def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def verify_file(path, expected):
    return hmac.compare_digest(sha256_file(path), expected.lower())
