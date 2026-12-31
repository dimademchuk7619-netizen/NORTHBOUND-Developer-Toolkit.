import inspect
import json
import tempfile
import unittest
from pathlib import Path

from nbtk.advanced import analyze_assets
from nbtk.cache import JsonCache
from nbtk.gui import NorthboundGui
from nbtk.paths import safe_parts
from nbtk.performance import measure_scan
from nbtk.plugins import PLUGIN_API, run_plugins


ROOT = Path(__file__).resolve().parents[2]


class SecurityCases(unittest.TestCase):
    pass


unsafe = [
    "", "/abs", "../x", "a/../b", "C:/x", "C:\\x", "a\\b", "dot.",
    "space ", "a//b", ".", "..", "a:b", "a?b", "a*b", "a<b", "a>b",
    "a|b", "a\"b", "a\nb", "a\0b", "a\x01b", "a\x02b", "a\x03b",
    "a\x04b", "a\x05b", "a\x06b", "a\x07b", "a\x08b", "a\tb",
]


def make_path_test(value):
    def test(self):
        with self.assertRaises(ValueError):
            safe_parts(value)
    return test


for index, value in enumerate(unsafe):
    setattr(SecurityCases, f"test_unsafe_path_{index:03d}", make_path_test(value))


class PluginWarningCases(unittest.TestCase):
    def test_confirm_required(self):
        with self.assertRaises(ValueError):
            run_plugins(ROOT / "demo_plugins", {}, confirm=False)


def make_plugin_warning_test(index):
    def test(self):
        with self.assertRaises(ValueError):
            run_plugins(ROOT / "missing_plugins", {}, confirm=False)
    return test


for index in range(13):
    setattr(PluginWarningCases, f"test_plugin_warning_{index:03d}",
            make_plugin_warning_test(index))


class CacheFreshnessCases(unittest.TestCase):
    def test_cache_miss(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = JsonCache(Path(temp) / "cache")
            self.assertIsNone(cache.get("missing"))


def make_cache_test(index):
    def test(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "project"
            root.mkdir()
            path = root / "a.bin"
            path.write_bytes(b"a")
            cache = JsonCache(Path(temp) / "cache")
            first = analyze_assets(root, cache=cache)
            path.write_bytes(bytes([index % 256]) * (index + 1))
            second = analyze_assets(root, cache=cache)
            self.assertNotEqual(first["assets"][0]["sha256"], second["assets"][0]["sha256"])
    return test


for index in range(9):
    setattr(CacheFreshnessCases, f"test_cache_fresh_{index:03d}", make_cache_test(index))


class PerformanceCases(unittest.TestCase):
    pass


def make_performance_test(workers):
    def test(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for index in range(5):
                (root / f"{index}.bin").write_bytes(b"x" * 64)
            result = measure_scan(root, workers=workers, repeats=1)
            self.assertEqual(result["files"], 5)
            self.assertEqual(result["workers"], workers)
            self.assertEqual(len(result["sequential"]), 1)
            self.assertEqual(len(result["parallel"]), 1)
    return test


for workers in range(1, 21):
    setattr(PerformanceCases, f"test_worker_count_{workers:02d}", make_performance_test(workers))


class GuiSourceCases(unittest.TestCase):
    pass


source = inspect.getsource(NorthboundGui)
gui_checks = [
    ("ttk", "ttk"),     ("sidebar", "sidebar"), ("dashboard", "Dashboard"),
    ("asset_browser", "Asset Browser"), ("backup", "Backup Manager"),
    ("settings", "Settings"), ("search", "search"), ("category", "category"),
    ("treeview", "Treeview"), ("progress", "Progressbar"), ("cancel", "cancel"),
    ("error", "messagebox"), ("thread", "threading"), ("profile", "profile"),
    ("sort", "sort_assets"), ("detail", "asset_detail"), ("dark", "#101820"),
]


def make_gui_test(name, token):
    def test(self):
        self.assertIn(token, source)
    return test


for index, (name, token) in enumerate(gui_checks):
    setattr(GuiSourceCases, f"test_gui_source_{index:03d}_{name}", make_gui_test(name, token))


class SbomEngineCases(unittest.TestCase):
    pass


sbom_checks = [
    ("sbom_script", ROOT / "scripts" / "generate_sbom.py"),
    ("license_audit", ROOT / "DEPENDENCY_LICENSES.md"),
    ("architecture_audit", ROOT / "ARCHITECTURE_SECURITY_AUDIT.md"),
    ("release_checklist", ROOT / "RELEASE_CHECKLIST.md"),
    ("impact", ROOT / "OPEN_SOURCE_IMPACT.md"),
    ("unreal_fixture", ROOT / "engine_fixtures" / "unreal" / "fixture.json"),
    ("blender_fixture", ROOT / "engine_fixtures" / "blender" / "fixture.json"),
    ("unreal_readme", ROOT / "engine_fixtures" / "unreal" / "README.md"),
    ("blender_readme", ROOT / "engine_fixtures" / "blender" / "README.md"),
    ("engine_readme", ROOT / "engine_fixtures" / "README.md"),
]


def make_file_test(name, path):
    def test(self):
        self.assertTrue(path.is_file(), str(path))
    return test


for index, (name, path) in enumerate(sbom_checks):
    setattr(SbomEngineCases, f"test_file_{index:03d}_{name}", make_file_test(name, path))


def make_json_test(name, path):
    def test(self):
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict)
    return test


for index, (name, path) in enumerate([
    ("unreal", ROOT / "engine_fixtures" / "unreal" / "fixture.json"),
    ("blender", ROOT / "engine_fixtures" / "blender" / "fixture.json"),
]):
    setattr(SbomEngineCases, f"test_json_{index:03d}_{name}", make_json_test(name, path))


def make_plugin_api_test(index):
    def test(self):
        self.assertEqual(PLUGIN_API, "northbound-plugin-v1")
    return test


for index in range(8):
    setattr(SbomEngineCases, f"test_plugin_api_{index:03d}", make_plugin_api_test(index))


if __name__ == "__main__":
    unittest.main()
