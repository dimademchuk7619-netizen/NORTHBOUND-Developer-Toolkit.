import os
import tempfile
import unittest
from pathlib import Path

from nbtk.ide import ProfessionalIde, KEYWORDS
from nbtk.gui import NorthboundGui


class IdeBackendCases(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.ide = ProfessionalIde.__new__(ProfessionalIde)
        class Project:
            def get(self):
                return self_temp.name
        self_temp = self.temp
        self.ide.project = Project()

    def tearDown(self):
        self.temp.cleanup()

    def test_safe_path_accepts_project_file(self):
        path = Path(self.temp.name) / "src" / "main.py"
        path.parent.mkdir()
        path.write_text("print('ok')", encoding="utf-8")
        self.assertEqual(self.ide._safe_path(path), path.resolve())

    def test_safe_path_rejects_traversal(self):
        outside = Path(self.temp.name).parent / "outside-stage10.py"
        with self.assertRaises(PermissionError):
            self.ide._safe_path(outside)

    def test_safe_path_rejects_symlink_escape(self):
        outside = Path(self.temp.name).parent / "outside-stage10-link.py"
        outside.write_text("outside", encoding="utf-8")
        link = Path(self.temp.name) / "escape.py"
        try:
            link.symlink_to(outside)
        except OSError:
            self.skipTest("Symlink creation unavailable")
        with self.assertRaises(PermissionError):
            self.ide._safe_path(link)
        outside.unlink()

    def test_syntax_languages_available(self):
        self.assertIn("def", KEYWORDS["python"].split())
        self.assertIn("class", KEYWORDS["cpp"].split())


class IdeGuiSmokeCases(unittest.TestCase):
    def test_gui_launch_and_ide_view(self):
        import tkinter
        try:
            root = tkinter.Tk()
            root.withdraw()
        except tkinter.TclError:
            self.skipTest("Tk display unavailable")
        gui = NorthboundGui(root)
        gui.show("ide")
        root.update_idletasks()
        self.assertEqual(len(gui.professional_ide.tab_data), 1)
        self.assertTrue(hasattr(gui.professional_ide, "explorer"))
        self.assertTrue(hasattr(gui.professional_ide, "ai_chat"))
        self.assertTrue(hasattr(gui.professional_ide, "terminal"))
        self.assertTrue(hasattr(gui.professional_ide, "git_diff_current"))
        root.destroy()


if __name__ == "__main__":
    unittest.main()
