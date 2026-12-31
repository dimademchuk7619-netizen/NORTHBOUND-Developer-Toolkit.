"""Desktop GUI using Tkinter and direct NORTHBOUND backend functions."""
import json
import threading
from pathlib import Path
from tkinter import Tk, BOTH, END, LEFT, RIGHT, X, Y, Frame, Label, Button, Entry, StringVar, Text, filedialog, messagebox, ttk

from .advanced import PROFILES, analyze_assets
from .benchmark import benchmark
from .cache import JsonCache
from .dashboard import write


def _safe_json(value):
    return json.dumps(value, indent=2, ensure_ascii=True)


class NorthboundGui:
    def __init__(self, root=None):
        self.root = root or Tk()
        self.root.title("NORTHBOUND Developer Toolkit")
        self.root.geometry("980x700")
        self.root.minsize(760, 560)
        self.project = StringVar()
        self.profile = StringVar(value="MEDIUM")
        self.status = StringVar(value="Ready")
        self._build()

    def _build(self):
        top = Frame(self.root, padx=12, pady=10)
        top.pack(fill=X)
        Label(top, text="NORTHBOUND Developer Toolkit", font=("TkDefaultFont", 18, "bold")).pack(side=LEFT)
        Label(top, textvariable=self.status).pack(side=RIGHT)
        select = Frame(self.root, padx=12, pady=6)
        select.pack(fill=X)
        Label(select, text="Project").pack(side=LEFT)
        Entry(select, textvariable=self.project).pack(side=LEFT, fill=X, expand=True, padx=8)
        Button(select, text="Browse", command=self.pick_project).pack(side=LEFT)
        actions = Frame(self.root, padx=12, pady=6)
        actions.pack(fill=X)
        Label(actions, text="Profile").pack(side=LEFT)
        ttk.Combobox(actions, textvariable=self.profile, values=list(PROFILES), state="readonly",
                     width=10).pack(side=LEFT, padx=6)
        for text, command in (
            ("Advanced analysis", self.advanced),
            ("Dashboard", self.dashboard),
            ("Benchmark", self.benchmark),
            ("Clear", self.clear),
        ):
            Button(actions, text=text, command=command).pack(side=LEFT, padx=4)
        self.output = Text(self.root, wrap="word", padx=10, pady=10)
        self.output.pack(fill=BOTH, expand=True, padx=12, pady=10)
        self.output.insert(END, "Select a project folder and choose an action.\n")

    def pick_project(self):
        path = filedialog.askdirectory(title="Select NORTHBOUND project")
        if path:
            self.project.set(path)

    def _run(self, function, success):
        project = self.project.get().strip()
        if not project:
            messagebox.showerror("NORTHBOUND", "Select a project folder.")
            return
        self.status.set("Running...")
        self.output.insert(END, "\nRunning...\n")

        def worker():
            try:
                result = function(Path(project))
                self.root.after(0, lambda: success(result))
            except (OSError, ValueError, KeyError, TypeError) as exc:
                self.root.after(0, lambda: self._error(exc))
        threading.Thread(target=worker, daemon=True).start()

    def _error(self, exc):
        self.status.set("Error")
        self.output.insert(END, f"\nError: {type(exc).__name__}: {exc}\n")
        messagebox.showerror("NORTHBOUND", str(exc))

    def advanced(self):
        def run(path):
            return analyze_assets(path, self.profile.get(), workers=0)
        self._run(run, lambda result: self._show(result, "Advanced analysis complete"))

    def dashboard(self):
        def run(path):
            report = analyze_assets(path, self.profile.get(), workers=0)
            output = Path.home() / "northbound-dashboard.html"
            write(report, output)
            return {"written": str(output), "asset_count": report["asset_count"]}
        self._run(run, lambda result: self._show(result, "Dashboard written"))

    def benchmark(self):
        def run(path):
            return benchmark(path, repeats=3, workers=0)
        self._run(run, lambda result: self._show(result, "Benchmark complete"))

    def _show(self, result, status):
        self.status.set(status)
        self.output.insert(END, "\n" + _safe_json(result) + "\n")
        self.output.see(END)

    def clear(self):
        self.output.delete("1.0", END)
        self.status.set("Ready")

    def mainloop(self):
        self.root.mainloop()


def main():
    NorthboundGui().mainloop()


if __name__ == "__main__":
    main()
