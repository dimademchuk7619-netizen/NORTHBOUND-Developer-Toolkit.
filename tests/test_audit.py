import tempfile
import unittest
from pathlib import Path
from northbound_toolkit.audit import audit

class AuditTests(unittest.TestCase):
    def test_project(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'Demo.uproject').write_text('{}')
            (p/'Content').mkdir()
            (p/'Content'/'Demo.uasset').write_bytes(b'123')
            result = audit(p)
            self.assertEqual(result['asset_count'], 1)
            self.assertEqual(result['asset_bytes'], 3)
            self.assertEqual(result['warnings'], [])
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(audit(d)['warnings'])
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                audit(Path(d)/'missing')
