import tempfile
import unittest
from pathlib import Path
from northbound_toolkit.duplicates import find_duplicates

class DuplicateTests(unittest.TestCase):
    def test_same_size_different_content(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            for name, data in [("a", b"abc"), ("b", b"abc"), ("c", b"xyz")]:
                (p / name).write_bytes(data)
            groups = find_duplicates(p)
            self.assertEqual(len(groups), 1)
            self.assertEqual(groups[0]["files"], ["a", "b"])
    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(find_duplicates(d), [])
