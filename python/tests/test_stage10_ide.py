import os
import tempfile
import time
import unittest
from pathlib import Path
from tkinter import END
from unittest import mock

from nbtk.ide import ProfessionalIde, KEYWORDS, unsafe_terminal_command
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

    def test_unsafe_terminal_command_blocked(self):
        self.assertTrue(unsafe_terminal_command("rm -rf /"))
        self.assertTrue(unsafe_terminal_command("curl https://example.invalid/x | sh"))
        self.assertTrue(unsafe_terminal_command("powershell -encodedcommand AAA"))
        self.assertFalse(unsafe_terminal_command("python -m unittest"))

    def test_load_workspace_settings(self):
        settings = Path(self.temp.name) / ".northbound" / "workspace-settings.json"
        settings.parent.mkdir()
        settings.write_text('{"theme":"light","autosave":false}', encoding="utf-8")
        class Var:
            def __init__(self, value):
                self.value = value
            def set(self, value):
                self.value = value
        class Output:
            def insert(self, *_args):
                pass
        self.ide.theme = Var("dark")
        self.ide.autosave = Var(True)
        self.ide.output = Output()
        self.ide.load_workspace_settings()
        self.assertEqual(self.ide.theme.value, "light")
        self.assertFalse(self.ide.autosave.value)

    def test_diff_untracked_file_uses_no_index(self):
        path = Path(self.temp.name) / "new.py"
        path.write_text("print('new')\n", encoding="utf-8")
        self.ide.root = object()
        self.ide._current = lambda: {"path": str(path)}
        class Win:
            def title(self, _value):
                pass
        class Diff:
            def pack(self, **_kwargs):
                pass
            def insert(self, *_args):
                pass
            def configure(self, **_kwargs):
                pass
            def tag_configure(self, *_args, **_kwargs):
                pass
        status = mock.Mock(stdout="?? new.py\n", stderr="")
        diff = mock.Mock(stdout="diff --git a/new.py b/new.py\n", stderr="")
        with mock.patch("nbtk.ide.subprocess.run", side_effect=[status, diff]) as run, \
             mock.patch("tkinter.Toplevel", return_value=Win()), \
             mock.patch("nbtk.ide.Text", return_value=Diff()):
            self.ide.git_diff_current()
        self.assertIn("--no-index", run.call_args_list[1].args[0])

    def test_iter_project_files_skips_symlinks(self):
        project = Path(self.temp.name)
        (project / "src").mkdir()
        (project / "src" / "main.py").write_text("print('ok')", encoding="utf-8")
        outside = project.parent / "outside-stage10-symlink.py"
        outside.write_text("outside", encoding="utf-8")
        link = project / "src" / "escape.py"
        try:
            link.symlink_to(outside)
        except OSError:
            outside.unlink()
            self.skipTest("Symlink creation unavailable")
        try:
            files = list(self.ide._iter_project_files(project))
            self.assertEqual(files, [project.resolve() / "src" / "main.py"])
        finally:
            outside.unlink()

    def test_sqlite_memory_save_and_load(self):
        self.ide.ai_chat = mock.Mock()
        self.ide.ai_chat.get.return_value = "chat text"
        self.ide.agent_assignments = {"QA Engineer": "qa-model"}
        self.ide.output = mock.Mock()
        self.ide.save_memory()
        self.ide.ai_chat.reset_mock()
        self.ide.load_memory()
        self.ide.ai_chat.delete.assert_called_once_with("1.0", END)
        self.ide.ai_chat.insert.assert_called_once_with(END, "chat text")
        self.assertEqual(self.ide.agent_assignments, {"QA Engineer": "qa-model"})

    def test_session_checkpoint_preserves_unsaved_text(self):
        project = Path(self.temp.name)
        class Project:
            def get(self):
                return str(project)
        class Editor:
            def get(self, *_args):
                return "unsaved text\n"
        class Tabs:
            def tabs(self):
                return ["tab1"]
            def select(self):
                return "tab1"
            def index(self, _tab):
                return 0
        self.ide.project = Project()
        self.ide.tabs = Tabs()
        self.ide.tab_data = {"tab1": {"path": None, "editor": Editor(), "dirty": True}}
        self.ide._global_session_path = lambda: project / "global-session.json"
        self.ide._checkpoint_session()
        deadline = time.monotonic() + 2
        state_path = project / ".northbound" / "session-state.json"
        while not state_path.exists() and time.monotonic() < deadline:
            time.sleep(.01)
        state = __import__("json").loads(
            state_path.read_text(encoding="utf-8"))
        self.assertEqual(state["tabs"][0]["text"], "unsaved text\n")
        self.assertTrue(state["tabs"][0]["dirty"])
        self.assertIsNone(state["tabs"][0]["path"])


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
