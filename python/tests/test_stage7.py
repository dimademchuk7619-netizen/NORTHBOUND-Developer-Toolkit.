import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from nbtk.cli import main
from nbtk.gui import NorthboundGui
from nbtk.plugins import PLUGIN_API, load_plugins, run_plugins


class TempCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def put(self, name, data=b"x"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()


class PluginTests(TempCase):
    def plugin(self, name="Demo"):
        return self.put("plugins/demo.py", (
            f"PLUGIN_API='{PLUGIN_API}'\nNAME='{name}'\n"
            "def analyze(report):\n"
            "    return {'asset_count': report.get('asset_count', 0)}\n"
        ).encode())

    def test_load_plugin(self):
        self.plugin()
        self.assertEqual(load_plugins(self.root / "plugins")[0]["name"], "Demo")

    def test_plugin_api(self):
        self.plugin()
        self.assertEqual(load_plugins(self.root / "plugins")[0]["module"].PLUGIN_API, PLUGIN_API)

    def test_run_plugin(self):
        self.plugin()
        result = run_plugins(self.root / "plugins", {"asset_count": 3}, confirm=True)
        self.assertEqual(result["results"][0]["result"]["asset_count"], 3)

    def test_missing_directory(self):
        with self.assertRaises(ValueError):
            load_plugins(self.root / "missing")

    def test_missing_api(self):
        self.put("plugins/a.py", b"NAME='A'\ndef analyze(r): return {}")
        with self.assertRaises(ValueError):
            load_plugins(self.root / "plugins")

    def test_missing_analyze(self):
        self.put("plugins/a.py", f"PLUGIN_API='{PLUGIN_API}'\nNAME='A'\n".encode())
        with self.assertRaises(ValueError):
            load_plugins(self.root / "plugins")

    def test_missing_name(self):
        self.put("plugins/a.py", f"PLUGIN_API='{PLUGIN_API}'\ndef analyze(r): return {{}}".encode())
        with self.assertRaises(ValueError):
            load_plugins(self.root / "plugins")

    def test_non_dict_result(self):
        self.put("plugins/a.py", (
            f"PLUGIN_API='{PLUGIN_API}'\nNAME='A'\n"
            "def analyze(r): return []\n"
        ).encode())
        with self.assertRaises(ValueError):
            run_plugins(self.root / "plugins", {}, confirm=True)

    def test_empty_directory(self):
        (self.root / "plugins").mkdir()
        self.assertEqual(load_plugins(self.root / "plugins"), [])

    def test_cli_list(self):
        self.plugin()
        code, out, _ = self.run_cli("plugins", self.root / "plugins")
        self.assertEqual(code, 0)
        self.assertIn('"demo"', out)

    def test_cli_run(self):
        self.plugin()
        report = self.put("report.json", b'{"asset_count":2}')
        code, out, _ = self.run_cli("plugins", self.root / "plugins", "--run", "--confirm",
                                    "--report", report)
        self.assertEqual(code, 0)
        self.assertIn('"asset_count": 2', out)

    def test_cli_run_requires_report(self):
        self.plugin()
        code, _, err = self.run_cli("plugins", self.root / "plugins", "--run")
        self.assertEqual(code, 1)
        self.assertIn("--report", err)


class GuiTests(unittest.TestCase):
    def test_gui_import(self):
        self.assertTrue(callable(NorthboundGui))

    def test_gui_status_ready(self):
        import tkinter
        try:
            root = tkinter.Tk()
            root.withdraw()
        except tkinter.TclError:
            self.skipTest("Tk display unavailable")
        gui = NorthboundGui(root)
        self.assertEqual(gui.status.get(), "Ready")
        root.destroy()

    def test_gui_profile_default(self):
        import tkinter
        try:
            root = tkinter.Tk()
            root.withdraw()
        except tkinter.TclError:
            self.skipTest("Tk display unavailable")
        gui = NorthboundGui(root)
        self.assertEqual(gui.profile.get(), "MEDIUM")
        root.destroy()


class DemoTests(TempCase):
    def test_demo_uproject(self):
        path = Path(__file__).resolve().parents[2] / "demo_project" / "Demo.uproject"
        self.assertTrue(path.is_file())
        self.assertEqual(json.loads(path.read_text())["EngineAssociation"], "5.8")

    def test_demo_dependencies(self):
        path = Path(__file__).resolve().parents[2] / "demo_project" / "Content" / "demo_dependencies.json"
        self.assertIn("texture", json.loads(path.read_text()))

    def test_demo_readme(self):
        path = Path(__file__).resolve().parents[2] / "demo_project" / "README.md"
        self.assertIn("placeholder", path.read_text())


class InfrastructureTests(unittest.TestCase):
    def root(self):
        return Path(__file__).resolve().parents[2]

    def test_quick_start(self):
        self.assertTrue((self.root() / "QUICK_START.md").is_file())

    def test_api_docs(self):
        self.assertTrue((self.root() / "docs" / "API.md").is_file())

    def test_plugin_docs(self):
        self.assertTrue((self.root() / "docs" / "PLUGIN_SYSTEM.md").is_file())

    def test_dependency_licenses(self):
        self.assertTrue((self.root() / "DEPENDENCY_LICENSES.md").is_file())

    def test_release_checklist(self):
        self.assertTrue((self.root() / "RELEASE_CHECKLIST.md").is_file())

    def test_impact(self):
        self.assertTrue((self.root() / "OPEN_SOURCE_IMPACT.md").is_file())

    def test_gui_spec(self):
        self.assertTrue((self.root() / "gui.spec").is_file())

    def test_windows_workflow(self):
        self.assertTrue((self.root() / ".github" / "workflows" / "windows-exe.yml").is_file())

    def test_reproducible_benchmark(self):
        self.assertTrue((self.root() / "scripts" / "reproducible_benchmark.py").is_file())


if __name__ == "__main__":
    unittest.main()
