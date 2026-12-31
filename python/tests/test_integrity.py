import hashlib
import tempfile
import unittest
from pathlib import Path
from nbtk.integrity import sha256_file, verify_file

class IntegrityTests(unittest.TestCase):
    def test_known_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample"
            p.write_bytes(b"abc")
            self.assertEqual(sha256_file(p), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    def test_multichunk(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample"
            data = b"x" * (2 * 1024 * 1024 + 1)
            p.write_bytes(data)
            self.assertTrue(verify_file(p, hashlib.sha256(data).hexdigest()))
    def test_modified_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample"
            p.write_bytes(b"original")
            expected = sha256_file(p)
            p.write_bytes(b"changed")
            self.assertFalse(verify_file(p, expected))
    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                sha256_file(Path(tmp) / "missing")
