import tempfile
import unittest
from pathlib import Path
from nbtk.health import health

class HealthTests(unittest.TestCase):
    def test_clean_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Demo.uproject").write_text("{}", encoding="utf-8")
            (root / "Config").mkdir()
            (root / "Config" / "DefaultEngine.ini").touch()
            self.assertEqual(health(root)["score"], 100)

    def test_missing_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Demo.uproject").write_text("{}", encoding="utf-8")
            self.assertEqual(health(root)["score"], 99)

    def test_missing_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Demo.uproject").write_text('{"Modules":[{"Name":"Demo"}]}', encoding="utf-8")
            self.assertEqual(health(root)["score"], 94)

    def test_missing_descriptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                health(Path(tmp))
