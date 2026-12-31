"""Professional Tkinter developer workspace embedded in NORTHBOUND."""
from __future__ import annotations

import json
import os
import re
import shlex
import sqlite3
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from tkinter import BOTH, END, LEFT, RIGHT, X, Y, BooleanVar, StringVar, Text, filedialog, messagebox, simpledialog, ttk
from tkinter.constants import VERTICAL

from .agents import agent_roles, assign_model
from .ai import provider_names, list_models, AIError, ModelListUnsupported
from .ai_studio import AIStudio
from .connection import load_key


KEYWORDS = {
    "python": "False None True and as assert async await break class continue def del "
             "elif else except finally for from global if import in is lambda nonlocal "
             "not or pass raise return try while with yield",
    "cpp": "auto bool break case catch class const constexpr continue default delete "
           "do double else enum explicit extern false float for friend if inline int "
           "long namespace new nullptr operator private protected public return "
           "short signed sizeof static struct switch template this throw true try "
           "typedef typename union unsigned using virtual void volatile while",
}

UNSAFE_TERMINAL_PATTERNS = (
    r"(^|[;&|]\s*)(rm\s+-rf\s+(/|~|\$HOME|/home|/workspaces))",
    r"(^|[;&|]\s*)(sudo\s+rm\s+-rf)",
    r"(^|[;&|]\s*)(del\s+/[fsq].*[a-z]:\\)",
    r"(^|[;&|]\s*)(format\s+[a-z]:)",
    r"(^|[;&|]\s*)(mkfs)",
    r"(^|[;&|]\s*)(shutdown|reboot|diskpart)",
    r"(^|[;&|]\s*)(reg\s+delete)",
    r"(curl|wget)\s+[^|]*\|\s*(sh|bash|zsh|powershell|pwsh)",
    r"(powershell|pwsh).*(-enc|-encodedcommand)",
    r"(bash|sh|zsh)\s+-c",
)


def unsafe_terminal_command(command: str) -> bool:
    lower = command.lower()
    return any(re.search(pattern, lower, re.IGNORECASE) for pattern in UNSAFE_TERMINAL_PATTERNS)


class ProfessionalIde:
    def __init__(self, parent, root, project_var, status_var=None):
        self.parent = parent
        self.root = root
        self.project = project_var
        self.status = status_var or StringVar(value="Ready")
        self.cancel = threading.Event()
        self.ai = AIStudio()
        self.agent_assignments = {}
        self.tab_data = {}
        self.theme = StringVar(value="dark")
        self.provider = StringVar(value="openai")
        self.model = StringVar(value="")
        self.base_url = StringVar(value="")
        self.agent_role = StringVar(value="Technical Director")
        self.agent_model = StringVar(value="")
        self.search_query = StringVar()
        self.replace_query = StringVar()
        self.progress = StringVar(value="0%")
        self.autosave = BooleanVar(value=True)
        self._build()
        self._apply_theme()
        self.theme.trace_add("write", lambda *_args: self._apply_theme())
        self._autosave_loop()
        self._restore_last_session()

    def _build(self):
        top = ttk.Frame(self.parent)
        top.pack(fill=X)
        ttk.Button(top, text="Open Project", command=self.open_project).pack(side=LEFT)
        ttk.Entry(top, textvariable=self.project).pack(side=LEFT, fill=X, expand=True, padx=6)
        ttk.Button(top, text="Index", command=self.index_project).pack(side=LEFT)
        ttk.Button(top, text="Refresh Git", command=self.refresh_git).pack(side=LEFT, padx=4)
        ttk.Combobox(top, textvariable=self.theme, values=("dark", "light"),
                     state="readonly", width=8).pack(side=RIGHT)
        ttk.Label(top, text="Theme").pack(side=RIGHT, padx=4)
        ttk.Button(top, text="Settings", command=self.workspace_settings).pack(side=RIGHT)
        ttk.Label(top, textvariable=self.status).pack(side=RIGHT, padx=8)

        body = ttk.Panedwindow(self.parent, orient="horizontal")
        body.pack(fill=BOTH, expand=True, pady=6)
        left = ttk.Frame(body, width=230)
        center = ttk.Frame(body, width=400)
        right = ttk.Frame(body, width=310)
        body.add(left, weight=1)
        body.add(center, weight=5)
        body.add(right, weight=2)
        body.after(200, lambda: (body.sashpos(0, 230), body.sashpos(1, 620)))

        ttk.Label(left, text="PROJECT EXPLORER", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        self.explorer = ttk.Treeview(left, show="tree")
        self.explorer.pack(fill=BOTH, expand=True)
        self.explorer.bind("<Double-1>", self._explorer_open)
        self.explorer.bind("<<TreeviewOpen>>", self._explorer_expand)
        ttk.Button(left, text="Refresh Explorer", command=self.refresh_explorer).pack(fill=X)
        ttk.Label(left, text="GIT CHANGES", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(8, 0))
        self.git = Text(left, height=8, wrap="word")
        self.git.pack(fill=X)
        ttk.Button(left, text="Commit (confirm)", command=self.git_commit).pack(fill=X)
        ttk.Button(left, text="Push (confirm)", command=self.git_push).pack(fill=X)
        ttk.Button(left, text="Diff Current File", command=self.git_diff_current).pack(fill=X)

        tab_controls = ttk.Frame(center)
        tab_controls.pack(fill=X)
        ttk.Button(tab_controls, text="New Tab", command=self._new_tab).pack(side=LEFT)
        ttk.Button(tab_controls, text="Close Tab", command=self._close_tab).pack(side=LEFT)
        self.tabs = ttk.Notebook(center)
        self.tabs.pack(fill=BOTH, expand=True)
        self.tabs.bind("<<NotebookTabChanged>>", self._tab_changed)
        self.tabs.bind("<Control-s>", lambda _e: self.save_current())
        self.tabs.bind("<Control-f>", lambda _e: self.find_replace())
        self.tabs.bind("<Control-h>", lambda _e: self.find_replace())
        self.tabs.bind("<Control-p>", lambda _e: self.quick_open())
        self.tabs.bind("<Control-Tab>", lambda _e: self._next_tab())
        self._new_tab()

        bottom = ttk.Panedwindow(center, orient="vertical")
        bottom.pack(fill=X, pady=4)
        output_frame = ttk.Frame(bottom)
        terminal_frame = ttk.Frame(bottom)
        problems_frame = ttk.Frame(bottom)
        bottom.add(output_frame, weight=1)
        bottom.add(terminal_frame, weight=1)
        bottom.add(problems_frame, weight=1)
        ttk.Label(output_frame, text="OUTPUT").pack(anchor="w")
        self.output = Text(output_frame, height=5)
        self.output.pack(fill=BOTH, expand=True)
        ttk.Label(terminal_frame, text="INTEGRATED TERMINAL (confirmation required)").pack(anchor="w")
        self.terminal = Text(terminal_frame, height=6)
        self.terminal.pack(fill=BOTH, expand=True)
        self.terminal_command = StringVar()
        term_controls = ttk.Frame(terminal_frame)
        term_controls.pack(fill=X)
        ttk.Entry(term_controls, textvariable=self.terminal_command).pack(side=LEFT, fill=X, expand=True)
        ttk.Button(term_controls, text="Run", command=self.run_terminal).pack(side=LEFT)
        ttk.Label(problems_frame, text="PROBLEMS").pack(anchor="w")
        self.problems = Text(problems_frame, height=5)
        self.problems.pack(fill=BOTH, expand=True)

        ttk.Label(right, text="AI STUDIO", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        provider_row = ttk.Frame(right)
        provider_row.pack(fill=X)
        ttk.Combobox(provider_row, textvariable=self.provider, values=provider_names(),
                     state="readonly", width=16).pack(side=LEFT)
        self.model_box = ttk.Combobox(provider_row, textvariable=self.model, width=18)
        self.model_box.pack(side=LEFT, padx=4)
        ttk.Button(provider_row, text="Models", command=self.refresh_models).pack(side=LEFT)
        ttk.Entry(right, textvariable=self.base_url).pack(fill=X, pady=4)
        self.ai_chat = Text(right, height=14, wrap="word")
        self.ai_chat.pack(fill=BOTH, expand=True)
        self.ai_input = Text(right, height=4, wrap="word")
        self.ai_input.pack(fill=X)
        ttk.Button(right, text="Send (external confirmation)", command=self.ai_send).pack(fill=X)
        ttk.Button(right, text="Cancel", command=self.ai.cancel.set).pack(fill=X)
        ttk.Label(right, text="AGENT MODEL ASSIGNMENT").pack(anchor="w", pady=(8, 0))
        ttk.Combobox(right, textvariable=self.agent_role, values=agent_roles(),
                     state="readonly").pack(fill=X)
        ttk.Entry(right, textvariable=self.agent_model).pack(fill=X, pady=4)
        ttk.Button(right, text="Assign", command=self.assign_agent).pack(fill=X)
        ttk.Label(right, text="PROJECT MEMORY / INDEX").pack(anchor="w", pady=(8, 0))
        ttk.Button(right, text="Save Memory", command=self.save_memory).pack(fill=X)
        ttk.Button(right, text="Load Memory", command=self.load_memory).pack(fill=X)
        ttk.Label(right, textvariable=self.progress).pack(anchor="w")
        ttk.Checkbutton(right, text="Autosave", variable=self.autosave).pack(anchor="w")

        self._search_window = None
        self._global_window = None
        self._diff_window = None
        self._global_results = None
        self.root.bind_all("<Control-s>", lambda _e: self.save_current())
        self.root.bind_all("<Control-f>", lambda _e: self.find_replace())
        self.root.bind_all("<Control-h>", lambda _e: self.find_replace())
        self.root.bind_all("<Control-p>", lambda _e: self.quick_open())
        self.root.bind_all("<Control-Tab>", lambda _e: self._next_tab())
        self.root.bind_all("<Control-w>", lambda _e: self._close_tab())

    def _new_tab(self, path=None):
        tab = ttk.Frame(self.tabs)
        editor = Text(tab, wrap="none", undo=True, maxundo=-1)
        lines = Text(tab, width=5, takefocus=0, wrap="none")
        self._configure_editor(editor, lines)
        lines.pack(side=LEFT, fill=Y)
        editor.pack(side=RIGHT, fill=BOTH, expand=True)
        editor.bind("<<Modified>>", lambda _e, e=editor, l=lines: self._modified(e, l))
        editor.bind("<KeyRelease>", lambda _e, e=editor, l=lines: self._update_lines(e, l))
        editor.bind("<MouseWheel>", lambda _e, e=editor, l=lines: self._update_lines(e, l))
        editor.bind("<ButtonRelease>", lambda _e, e=editor, l=lines: self._update_lines(e, l))
        title = Path(path).name if path else "Untitled"
        self.tabs.add(tab, text=title)
        self.tabs.select(tab)
        self.tab_data[str(tab)] = {"path": path, "editor": editor, "lines": lines, "dirty": False}
        self._update_lines(editor, lines)
        if path:
            self._load_file(path, editor)
        return tab

    def _tab_changed(self, _event=None):
        tab = self.tabs.select()
        if tab:
            data = self.tab_data.get(tab)
            if data:
                self._update_lines(data["editor"], data["lines"])

    def _next_tab(self):
        tabs = self.tabs.tabs()
        if not tabs:
            return
        current = self.tabs.index("current")
        self.tabs.select(tabs[(current + 1) % len(tabs)])

    def _close_tab(self):
        tab = self.tabs.select()
        if not tab:
            return
        data = self.tab_data.get(tab)
        if data and data["dirty"] and not messagebox.askyesno(
                "NORTHBOUND", "Close this modified tab without saving?"):
            return
        self.tabs.forget(tab)
        self.tab_data.pop(tab, None)
        if not self.tabs.tabs():
            self._new_tab()

    def _open_search_result(self, path):
        try:
            self._new_tab(str(self._safe_path(path)))
        except (OSError, PermissionError) as exc:
            messagebox.showerror("NORTHBOUND", str(exc))

    def _configure_editor(self, editor, lines=None):
        theme = getattr(self, "theme", None)
        dark = theme.get() == "dark" if theme is not None else True
        bg = "#101820" if dark else "#f4f6f8"
        fg = "#e7edf3" if dark else "#17202a"
        editor.configure(bg=bg, fg=fg, insertbackground=fg,
                         selectbackground="#355070" if dark else "#b8d7ff")
        colors = {
            "keyword": "#79c0ff" if dark else "#005cc5",
            "string": "#a5d6ff" if dark else "#032f62",
            "comment": "#8b949e" if dark else "#6a737d",
            "number": "#d2a8ff" if dark else "#005cc5",
            "search": "#39d0ff" if dark else "#005cc5",
        }
        for tag, color in colors.items():
            editor.tag_configure(tag, foreground=color)
        editor.tag_configure("search", background="#355070" if dark else "#d8eaff")
        if lines is not None:
            lines.configure(bg=bg, fg="#8b949e" if dark else "#6a737d",
                            insertbackground=fg)

    def _current(self):
        tab = self.tabs.select()
        return self.tab_data.get(tab) if tab else None

    def _modified(self, editor, lines):
        if editor.edit_modified():
            current = self._current()
            if current and current["editor"] is editor:
                current["dirty"] = True
            editor.edit_modified(False)
        self._update_lines(editor, lines)

    def _update_lines(self, editor, lines):
        lines.delete("1.0", END)
        count = int(editor.index("end-1c").split(".")[0])
        lines.insert(END, "\n".join(str(i) for i in range(1, count + 1)))
        lines.yview_moveto(editor.yview()[0])
        self._highlight(editor)

    def _highlight(self, editor):
        for tag in ("keyword", "string", "comment", "number"):
            editor.tag_remove(tag, "1.0", END)
        text = editor.get("1.0", END)
        path = self._current()["path"] if self._current() else None
        suffix = Path(path).suffix.lower() if path else ""
        language = "python" if suffix == ".py" else "cpp" if suffix in (".cpp", ".cc", ".cxx", ".h", ".hpp") else "json" if suffix == ".json" else "yaml" if suffix in (".yaml", ".yml") else ""
        for tag, pattern in (
            ("string", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
            ("comment", r"#.*$" if language in ("python", "yaml") else r"//.*$"),
            ("number", r"\b\d+(?:\.\d+)?\b"),
        ):
            for match in re.finditer(pattern, text, re.MULTILINE):
                editor.tag_add(tag, f"1.0+{match.start()}c", f"1.0+{match.end()}c")
        if language in KEYWORDS:
            for match in re.finditer(r"\b[A-Za-z_]\w*\b", text):
                if match.group(0) in KEYWORDS[language].split():
                    editor.tag_add("keyword", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
        if language in ("json", "yaml"):
            for match in re.finditer(r"^[ \t]*[\"']?[A-Za-z_][\w -]*[\"']?\s*:", text, re.MULTILINE):
                editor.tag_add("keyword", f"1.0+{match.start()}c", f"1.0+{match.end()}c")

    def _safe_path(self, path):
        project = Path(self.project.get()).resolve()
        candidate = Path(path)
        if not candidate.is_absolute():
            candidate = project / candidate
        resolved = candidate.resolve()
        try:
            resolved.relative_to(project)
        except ValueError:
            raise PermissionError("Path traversal or symlink escape rejected")
        if candidate.is_symlink() and resolved != candidate.absolute():
            raise PermissionError("Symlink target rejected")
        return resolved

    def open_project(self):
        path = filedialog.askdirectory(title="Open NORTHBOUND project")
        if path:
            self.project.set(path)
            self.load_workspace_settings()
            self.load_session_state()
            self.refresh_explorer()
            self.refresh_git()

    def refresh_explorer(self):
        project = Path(self.project.get())
        self.explorer.delete(*self.explorer.get_children())
        if not project.is_dir():
            return
        root = self.explorer.insert("", END, text=project.name,
                                     values=(str(project), "0"))
        self._populate_tree(root, project, 0)
        self.explorer.item(root, open=True)

    def _populate_tree(self, node, path, depth):
        try:
            entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        except OSError:
            return
        for entry in entries:
            if entry.name in (".git", ".northbound", "__pycache__"):
                continue
            if entry.is_symlink():
                continue
            child = self.explorer.insert(node, END, text=entry.name,
                                         values=(str(entry), str(depth + 1)))
            if entry.is_dir():
                self.explorer.insert(child, END, text="Loading...",
                                     values=("__loading__", str(depth + 1)))

    def _explorer_expand(self, _event):
        item = self.explorer.focus()
        values = self.explorer.item(item, "values")
        if not values:
            return
        children = self.explorer.get_children(item)
        if len(children) != 1:
            return
        loading = self.explorer.item(children[0], "values")
        if not loading or loading[0] != "__loading__":
            return
        path = Path(values[0])
        depth = int(values[1])
        self.explorer.delete(children[0])
        self._populate_tree(item, path, depth)

    def _explorer_open(self, _event):
        item = self.explorer.focus()
        values = self.explorer.item(item, "values")
        if values:
            path = Path(values[0])
            if path.is_file():
                self._new_tab(str(path))

    def _load_file(self, path, editor):
        try:
            safe = self._safe_path(path)
            text = safe.read_text(encoding="utf-8", errors="replace")
            editor.delete("1.0", END)
            editor.insert(END, text)
            editor.edit_modified(False)
            self._highlight(editor)
        except Exception as exc:
            messagebox.showerror("NORTHBOUND", str(exc))

    def quick_open(self):
        path = filedialog.askopenfilename(initialdir=self.project.get())
        if path:
            try:
                self._new_tab(str(self._safe_path(path)))
            except PermissionError as exc:
                messagebox.showerror("NORTHBOUND", str(exc))

    def save_current(self):
        current = self._current()
        if not current:
            return
        path = current["path"]
        if not path:
            path = filedialog.asksaveasfilename(initialdir=self.project.get())
            if not path:
                return
            current["path"] = path
            self.tabs.item(self.tabs.select(), text=Path(path).name)
        try:
            safe = self._safe_path(path)
            safe.write_text(current["editor"].get("1.0", END), encoding="utf-8")
            current["dirty"] = False
            current["editor"].edit_modified(False)
            self.status.set("Saved")
            self.output.insert(END, f"Saved {safe}\n")
        except Exception as exc:
            messagebox.showerror("NORTHBOUND", str(exc))

    def find_replace(self):
        if self._search_window and self._search_window.winfo_exists():
            self._search_window.lift()
            return
        win = self._search_window = __import__("tkinter").Toplevel(self.root)
        win.title("Search and Replace")
        ttk.Entry(win, textvariable=self.search_query).pack(fill=X, padx=8, pady=4)
        ttk.Entry(win, textvariable=self.replace_query).pack(fill=X, padx=8, pady=4)
        ttk.Button(win, text="Find", command=self._find).pack(side=LEFT, padx=8)
        ttk.Button(win, text="Replace", command=self._replace).pack(side=LEFT)
        ttk.Button(win, text="Global Search", command=self.global_search).pack(side=LEFT, padx=8)

    def _find(self):
        current = self._current()
        query = self.search_query.get()
        if current and query:
            editor = current["editor"]
            pos = editor.search(query, editor.index("insert"), END)
            if not pos:
                pos = editor.search(query, "1.0", END)
            if pos:
                editor.tag_remove("search", "1.0", END)
                end = f"{pos}+{len(query)}c"
                editor.tag_add("search", pos, end)
                editor.mark_set("insert", end)
                editor.see(pos)

    def _replace(self):
        current = self._current()
        if not current:
            return
        editor = current["editor"]
        query, replacement = self.search_query.get(), self.replace_query.get()
        if query:
            text = editor.get("1.0", END)
            editor.delete("1.0", END)
            editor.insert(END, text.replace(query, replacement))
            current["dirty"] = True

    def global_search(self):
        query = self.search_query.get().strip()
        project = Path(self.project.get()).resolve()
        if not query or not project.is_dir():
            return
        if self._global_window and self._global_window.winfo_exists():
            self._global_window.lift()
            self._global_results.delete("1.0", END)
        else:
            self._global_window = __import__("tkinter").Toplevel(self.root)
            self._global_window.title("Global Project Search")
            self._global_results = Text(self._global_window, wrap="word")
            self._configure_editor(self._global_results)
            self._global_results.pack(fill=BOTH, expand=True)
        results = self._global_results
        results.insert(END, "Searching...\n")

        def worker():
            found = []
            for path in self._iter_project_files(project):
                try:
                    if path.stat().st_size > 2_000_000:
                        continue
                    text = path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                for line_no, line in enumerate(text.splitlines(), 1):
                    if query.lower() in line.lower():
                        found.append((path, line_no, line.strip()))

            def render():
                results.delete("1.0", END)
                if not found:
                    results.insert(END, "No matches")
                    return
                for index, (path, line_no, line) in enumerate(found):
                    rel = path.relative_to(project).as_posix()
                    tag = f"result-{index}"
                    start = results.index(END)
                    results.insert(END, f"{rel}:{line_no}: {line}\n")
                    end = results.index(END)
                    results.tag_add(tag, start, end)
                    results.tag_configure(tag, foreground="#39d0ff")
                    results.tag_bind(tag, "<Button-1>",
                                     lambda _e, p=str(path): self._open_search_result(p))
            self.root.after(0, render)
        threading.Thread(target=worker, daemon=True).start()

    def refresh_git(self):
        project = self.project.get()
        if not project:
            return
        try:
            result = subprocess.run(["git", "-C", project, "status", "--porcelain"],
                                    capture_output=True, text=True, timeout=10, check=False)
            self.git.delete("1.0", END)
            self.git.insert(END, result.stdout or "Working tree clean")
            self.problems.insert(END, result.stderr)
        except (OSError, subprocess.SubprocessError) as exc:
            self.git.delete("1.0", END)
            self.git.insert(END, f"Git unavailable: {exc}")

    def git_commit(self):
        project = self.project.get()
        message = simpledialog.askstring("NORTHBOUND", "Commit message", parent=self.root)
        if not project or not message:
            return
        if not messagebox.askyesno("NORTHBOUND", "Commit changes to this repository?"):
            return
        try:
            subprocess.run(["git", "-C", project, "add", "-A"], check=True, timeout=30)
            result = subprocess.run(["git", "-C", project, "commit", "-m", message],
                                    capture_output=True, text=True, timeout=30, check=False)
            self.output.insert(END, result.stdout + result.stderr)
            self.refresh_git()
        except (OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror("NORTHBOUND", str(exc))

    def git_push(self):
        project = self.project.get()
        if not project or not messagebox.askyesno("NORTHBOUND", "Push current branch to upstream?"):
            return
        try:
            result = subprocess.run(["git", "-C", project, "push"],
                                    capture_output=True, text=True, timeout=60, check=False)
            self.output.insert(END, result.stdout + result.stderr)
        except (OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror("NORTHBOUND", str(exc))

    def git_diff_current(self):
        current = self._current()
        project = Path(self.project.get())
        if not current or not current["path"] or not project.is_dir():
            return
        try:
            safe = self._safe_path(current["path"])
            rel = safe.relative_to(project.resolve()).as_posix()
            status = subprocess.run(["git", "-C", str(project), "status", "--porcelain", "--", rel],
                                    capture_output=True, text=True, timeout=10, check=False)
            if status.stderr:
                raise OSError(status.stderr.strip())
            if status.stdout.startswith("?? "):
                empty = tempfile.NamedTemporaryFile(prefix="northbound-empty-", delete=False)
                empty.close()
                try:
                    result = subprocess.run(
                        ["git", "-C", str(project), "diff", "--no-index", "--", empty.name, rel],
                        capture_output=True, text=True, timeout=15, check=False)
                finally:
                    Path(empty.name).unlink(missing_ok=True)
            else:
                result = subprocess.run(["git", "-C", str(project), "diff", "HEAD", "--", rel],
                                        capture_output=True, text=True, timeout=15, check=False)
            if result.stderr:
                raise OSError(result.stderr.strip())
        except (OSError, PermissionError, ValueError) as exc:
            messagebox.showerror("NORTHBOUND", str(exc))
            return
        win = __import__("tkinter").Toplevel(self.root)
        win.title(f"Diff: {safe.name}")
        diff = Text(win, wrap="none")
        self._configure_editor(diff)
        diff.pack(fill=BOTH, expand=True)
        diff.insert(END, result.stdout or "No diff against HEAD")

    def run_terminal(self):
        command = self.terminal_command.get().strip()
        project = self.project.get()
        if not command or not project:
            return
        if unsafe_terminal_command(command):
            messagebox.showerror("NORTHBOUND", "Unsafe terminal command blocked")
            return
        if not messagebox.askyesno("NORTHBOUND", f"Run this command in project folder?\n\n{command}"):
            return
        self.terminal.insert(END, f"\n$ {command}\n")

        def worker():
            try:
                argv = shlex.split(command, posix=os.name != "nt")
                proc = subprocess.Popen(argv, cwd=project, shell=False,
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        text=True)
                assert proc.stdout
                for line in proc.stdout:
                    self.root.after(0, lambda v=line: self.terminal.insert(END, v))
                proc.wait()
                self.root.after(0, lambda: self.terminal.insert(END, f"[exit {proc.returncode}]\n"))
            except Exception as exc:
                self.root.after(0, lambda: self.terminal.insert(END, f"ERROR: {exc}\n"))
        threading.Thread(target=worker, daemon=True).start()

    def index_project(self):
        project = Path(self.project.get()).resolve()
        if not project.is_dir():
            return
        db = project / ".northbound" / "project-memory.sqlite"
        db.parent.mkdir(parents=True, exist_ok=True)
        self.progress.set("Indexing...")
        self.cancel.clear()

        def worker():
            conn = sqlite3.connect(db)
            conn.execute("CREATE TABLE IF NOT EXISTS project_index(path TEXT PRIMARY KEY,mtime REAL,size INTEGER)")
            conn.execute("CREATE TABLE IF NOT EXISTS memory(key TEXT PRIMARY KEY,value TEXT)")
            count = 0
            seen = set()
            existing = {row[0]: (row[1], row[2])
                        for row in conn.execute("SELECT path,mtime,size FROM project_index")}
            changed = []
            try:
                for path in self._iter_project_files(project):
                    if self.cancel.is_set():
                        return
                    try:
                        rel = path.relative_to(project).as_posix()
                        seen.add(rel)
                        stat = path.stat()
                        if stat.st_size > 5_000_000:
                            conn.execute("DELETE FROM project_index WHERE path=?", (rel,))
                            continue
                        old = existing.get(rel)
                        if old != (stat.st_mtime, stat.st_size):
                            changed.append((rel, stat.st_mtime, stat.st_size))
                        count += 1
                    except OSError:
                        continue
                conn.executemany("INSERT OR REPLACE INTO project_index(path,mtime,size) VALUES(?,?,?)",
                                 changed)
                existing_paths = set(existing)
                conn.executemany("DELETE FROM project_index WHERE path=?",
                                 ((path,) for path in existing_paths - seen))
                conn.commit()
                self.root.after(0, lambda: self.progress.set(f"Indexed {count} files"))
            except Exception as exc:
                self.root.after(0, lambda: self.output.insert(END, f"Index error: {exc}\n"))
            finally:
                conn.close()
        threading.Thread(target=worker, daemon=True).start()

    def _iter_project_files(self, project):
        project = Path(project).resolve()
        excluded = {".git", ".northbound", "__pycache__"}
        for root, dirs, files in os.walk(project, followlinks=False):
            dirs[:] = [
                name for name in dirs
                if name not in excluded and not (Path(root) / name).is_symlink()
            ]
            for name in files:
                path = Path(root) / name
                if not path.is_symlink():
                    yield path

    def save_memory(self):
        project = Path(self.project.get())
        if not project.is_dir():
            return
        db = project / ".northbound" / "project-memory.sqlite"
        db.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(db)
        conn.execute("CREATE TABLE IF NOT EXISTS memory(key TEXT PRIMARY KEY,value TEXT)")
        conn.execute("INSERT OR REPLACE INTO memory(key,value) VALUES(?,?)",
                     ("session", json.dumps({"chat": self.ai_chat.get("1.0", END),
                                             "agents": self.agent_assignments})))
        conn.commit()
        conn.close()
        self.output.insert(END, "Project memory saved to SQLite\n")

    def load_memory(self):
        project = Path(self.project.get())
        db = project / ".northbound" / "project-memory.sqlite"
        if not db.exists():
            return
        conn = sqlite3.connect(db)
        row = conn.execute("SELECT value FROM memory WHERE key='session'").fetchone()
        conn.close()
        if row:
            data = json.loads(row[0])
            self.ai_chat.delete("1.0", END)
            self.ai_chat.insert(END, data.get("chat", ""))
            self.agent_assignments = data.get("agents", {})

    def _global_session_path(self) -> Path:
        return Path.home() / ".northbound" / "session-state.json"

    def _project_session_path(self, project: Path) -> Path:
        return project / ".northbound" / "session-state.json"

    def _write_json_atomic(self, path: Path, data: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp",
                                         dir=path.parent)
        os.close(fd)
        temp = Path(temp_name)
        temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        try:
            temp.chmod(0o600)
        except OSError:
            pass
        temp.replace(path)

    def _checkpoint_session(self) -> None:
        project_text = self.project.get().strip()
        if not project_text:
            return
        project = Path(project_text).resolve()
        if not project.is_dir():
            return
        tabs = []
        for tab in self.tabs.tabs():
            data = self.tab_data.get(tab)
            if not data:
                continue
            tabs.append({
                "path": data["path"],
                "text": data["editor"].get("1.0", END),
                "dirty": data["dirty"],
            })
        current = self.tabs.select()
        state = {"project": str(project), "tabs": tabs,
                 "current": self.tabs.index(current) if current else 0}
        def write_checkpoint():
            self._write_json_atomic(self._project_session_path(project), state)
            self._write_json_atomic(self._global_session_path(), {"project": str(project)})
        threading.Thread(target=write_checkpoint, daemon=True).start()

    def _restore_session(self, project: Path) -> None:
        path = self._project_session_path(project)
        if not path.is_file():
            return
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
            tabs = state.get("tabs", [])
            if not isinstance(tabs, list):
                return
            for tab in self.tabs.tabs():
                self.tabs.forget(tab)
                self.tab_data.pop(tab, None)
            for entry in tabs:
                if not isinstance(entry, dict):
                    continue
                file_path = entry.get("path")
                tab = self._new_tab(file_path)
                data = self.tab_data[str(tab)]
                data["editor"].delete("1.0", END)
                data["editor"].insert(END, entry.get("text", ""))
                data["dirty"] = bool(entry.get("dirty", False))
                data["editor"].edit_modified(False)
            if not self.tabs.tabs():
                self._new_tab()
            current = state.get("current", 0)
            if isinstance(current, int) and 0 <= current < len(self.tabs.tabs()):
                self.tabs.select(self.tabs.tabs()[current])
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
            self.output.insert(END, f"Session restore error: {exc}\n")

    def load_session_state(self) -> None:
        project = Path(self.project.get()).resolve()
        if project.is_dir():
            self._restore_session(project)

    def _restore_last_session(self) -> None:
        path = self._global_session_path()
        if not path.is_file():
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            project = Path(data.get("project", "")).resolve()
            if project.is_dir():
                self.project.set(str(project))
                self.load_workspace_settings()
                self.load_session_state()
                self.refresh_explorer()
                self.refresh_git()
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return

    def refresh_models(self):
        try:
            models = list_models(self.provider.get(), self.base_url.get(),
                                 load_key("NORTHBOUND-AI", self.provider.get()))
            self.model_box.configure(values=models)
            if models:
                self.model.set(models[0])
        except (ModelListUnsupported, Exception) as exc:
            messagebox.showerror("NORTHBOUND", str(exc))

    def assign_agent(self):
        role = self.agent_role.get()
        model = self.agent_model.get().strip()
        if not model:
            return
        self.agent_assignments = assign_model(self.agent_assignments, role, model)
        self.output.insert(END, f"Assigned {role} -> {model}\n")

    def ai_send(self):
        text = self.ai_input.get("1.0", END).strip()
        if not text or not messagebox.askyesno(
                "NORTHBOUND", "Send this prompt and selected project context to external provider?"):
            return
        self.ai.cancel.clear()
        current = self._current()
        context = ""
        if current:
            editor = current["editor"]
            selected = editor.get("sel.first", "sel.last") if editor.tag_ranges("sel") else ""
            content = selected or editor.get("1.0", END)
            if content.strip():
                label = current["path"] or "Untitled"
                context = f"Current IDE context ({label}):\n{content[:12000]}"
                self.ai.add_context(context)

        def delta(value):
            self.root.after(0, lambda: self.ai_chat.insert(END, value))

        def worker():
            try:
                response = self.ai.send(self.provider.get(), self.model.get(), text,
                                        stream=True, base_url=self.base_url.get(),
                                        api_key_value=load_key("NORTHBOUND-AI", self.provider.get()),
                                        on_delta=delta)
                self.root.after(0, lambda: self.ai_chat.insert(END, f"\n{response}\n"))
            except (AIError, OSError, ValueError) as exc:
                self.root.after(0, lambda: self.ai_chat.insert(END, f"\nERROR: {exc}\n"))
        self.ai_chat.insert(END, f"\nUSER: {text}\nASSISTANT: ")
        threading.Thread(target=worker, daemon=True).start()

    def workspace_settings(self):
        project = Path(self.project.get())
        if not project.is_dir():
            return
        path = project / ".northbound" / "workspace-settings.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        settings = {"theme": self.theme.get(), "autosave": self.autosave.get()}
        path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        self.output.insert(END, f"Workspace settings saved to {path}\n")

    def load_workspace_settings(self):
        project = Path(self.project.get())
        path = project / ".northbound" / "workspace-settings.json"
        if not path.is_file():
            return
        try:
            settings = json.loads(path.read_text(encoding="utf-8"))
            if settings.get("theme") in ("dark", "light"):
                self.theme.set(settings["theme"])
            if isinstance(settings.get("autosave"), bool):
                self.autosave.set(settings["autosave"])
        except (OSError, json.JSONDecodeError, TypeError) as exc:
            self.output.insert(END, f"Workspace settings error: {exc}\n")

    def _apply_theme(self):
        style = ttk.Style(self.root)
        dark = self.theme.get() == "dark"
        bg = "#101820" if dark else "#f4f6f8"
        fg = "#e7edf3" if dark else "#17202a"
        style.configure(".", background=bg, foreground=fg)
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", background="#223344" if dark else "#dfe6ed", foreground=fg)
        style.configure("Treeview", background=bg, foreground=fg, fieldbackground=bg)
        style.configure("TNotebook", background=bg)
        style.configure("TNotebook.Tab", background=bg, foreground=fg)
        for widget in (self.ai_chat, self.ai_input, self.output, self.terminal,
                       self.problems, self.git):
            widget.configure(bg="#162330" if dark else "#ffffff",
                             fg="#e7edf3" if dark else "#17202a",
                             insertbackground=fg)
        for data in getattr(self, "tab_data", {}).values():
            self._configure_editor(data["editor"], data["lines"])
        if getattr(self, "_global_results", None):
            self._configure_editor(self._global_results)

    def _autosave_loop(self):
        if self.autosave.get():
            current = self._current()
            if current and current["dirty"] and current["path"]:
                self.save_current()
        self._checkpoint_session()
        self.root.after(3000, self._autosave_loop)

