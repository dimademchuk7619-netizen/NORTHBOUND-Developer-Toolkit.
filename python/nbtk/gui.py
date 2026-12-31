"""Production Tkinter GUI using ttk and direct NORTHBOUND backends."""
import json
import threading
from pathlib import Path
from tkinter import Tk, BOTH, END, LEFT, RIGHT, X, Y, Frame, Label, Button, Entry, StringVar, Text, filedialog, messagebox, ttk, TclError

from .advanced import PROFILES, analyze_assets
from .benchmark import benchmark
from .dashboard import write


class NorthboundGui:
    def __init__(self, root=None):
        self.root = root or Tk()
        self.root.title("NORTHBOUND Developer Toolkit")
        self.root.geometry("1180x760")
        self.root.minsize(900, 620)
        self.project = StringVar()
        self.profile = StringVar(value="MEDIUM")
        self.search = StringVar()
        self.category = StringVar(value="all")
        self.status = StringVar(value="Ready")
        self.progress = StringVar(value="0%")
        self.cancel_event = threading.Event()
        self._assets = []
        self._configure_style()
        self._build()

    def _configure_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except TclError:
            pass
        style.configure(".", background="#101820", foreground="#e7edf3")
        style.configure("TFrame", background="#101820")
        style.configure("TLabel", background="#101820", foreground="#e7edf3")
        style.configure("TButton", background="#223344", foreground="#ffffff", padding=8)
        style.map("TButton", background=[("active", "#315efb")])
        style.configure("TCombobox", fieldbackground="#162330", background="#162330",
                        foreground="#ffffff", arrowcolor="#ffffff")
        style.configure("Treeview", background="#162330", foreground="#e7edf3",
                        fieldbackground="#162330", rowheight=26)
        style.configure("Treeview.Heading", background="#223344", foreground="#ffffff")
        style.configure("Horizontal.TProgressbar", background="#39d0ff",
                        troughcolor="#223344")

    def _build(self):
        sidebar = ttk.Frame(self.root, width=210, padding=12)
        sidebar.pack(side=LEFT, fill=Y)
        ttk.Label(sidebar, text="NORTHBOUND", font=("TkDefaultFont", 18, "bold")).pack(pady=(8, 24))
        for name, view in (
            ("Dashboard", "dashboard"), ("Asset Browser", "assets"),
            ("Backup Manager", "backup"), ("Settings", "settings"),
        ):
            ttk.Button(sidebar, text=name, command=lambda v=view: self.show(v)).pack(fill=X, pady=4)
        ttk.Label(sidebar, text="Profile").pack(anchor="w", pady=(24, 4))
        ttk.Combobox(sidebar, textvariable=self.profile, values=list(PROFILES),
                     state="readonly").pack(fill=X)
        ttk.Label(sidebar, textvariable=self.status).pack(side="bottom", pady=12)
        main = ttk.Frame(self.root, padding=16)
        main.pack(side=RIGHT, fill=BOTH, expand=True)
        project = ttk.Frame(main)
        project.pack(fill=X, pady=(0, 10))
        ttk.Label(project, text="Project").pack(side=LEFT)
        ttk.Entry(project, textvariable=self.project).pack(side=LEFT, fill=X, expand=True, padx=8)
        ttk.Button(project, text="Browse", command=self.pick_project).pack(side=LEFT)
        self.views = {}
        for name in ("dashboard", "assets", "backup", "settings"):
            frame = ttk.Frame(main)
            self.views[name] = frame
        self._dashboard_view()
        self._assets_view()
        self._backup_view()
        self._settings_view()
        self.show("dashboard")

    def _dashboard_view(self):
        f = self.views["dashboard"]
        ttk.Label(f, text="Dashboard", font=("TkDefaultFont", 22, "bold")).pack(anchor="w")
        ttk.Label(f, text="Real local project analysis. No fabricated data.",
                  foreground="#9fb1bf").pack(anchor="w", pady=(0, 16))
        actions = ttk.Frame(f)
        actions.pack(fill=X)
        for text, command in (
            ("Advanced Analysis", self.advanced), ("Write Dashboard", self.dashboard),
            ("Benchmark", self.benchmark),
        ):
            ttk.Button(actions, text=text, command=command).pack(side=LEFT, padx=(0, 8))
        self.progressbar = ttk.Progressbar(f, variable=self.progress, maximum=100)
        self.progressbar.pack(fill=X, pady=16)
        self.output = Text(f, wrap="word", bg="#162330", fg="#e7edf3", insertbackground="#ffffff")
        self.output.pack(fill=BOTH, expand=True)
        self.output.insert(END, "Select a project and run an action.\n")

    def _assets_view(self):
        f = self.views["assets"]
        ttk.Label(f, text="Asset Browser", font=("TkDefaultFont", 22, "bold")).pack(anchor="w")
        controls = ttk.Frame(f)
        controls.pack(fill=X, pady=10)
        ttk.Entry(controls, textvariable=self.search).pack(side=LEFT, fill=X, expand=True)
        ttk.Combobox(controls, textvariable=self.category,
                     values=("all", "texture", "geometry", "material", "audio", "unreal", "other"),
                     state="readonly", width=12).pack(side=LEFT, padx=8)
        ttk.Button(controls, text="Apply", command=self.apply_asset_filter).pack(side=LEFT)
        cols = ("path", "category", "bytes", "sha256")
        self.tree = ttk.Treeview(f, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col.title(), command=lambda c=col: self.sort_assets(c))
            self.tree.column(col, width=220 if col == "path" else 120,
                             anchor="w", stretch=True)
        self.tree.pack(fill=BOTH, expand=True)
        self.tree.bind("<Double-1>", self.asset_detail)

    def _backup_view(self):
        f = self.views["backup"]
        ttk.Label(f, text="Backup Manager", font=("TkDefaultFont", 22, "bold")).pack(anchor="w")
        ttk.Label(f, text="Backend actions are available from CLI. GUI backup manager "
                  "shows a safe confirmation boundary; no automatic destructive action.",
                  foreground="#9fb1bf").pack(anchor="w", pady=12)
        ttk.Button(f, text="Select Backup Source", command=self.pick_project).pack(anchor="w")
        ttk.Label(f, text="Use CLI backup/verify/restore for atomic filesystem operations.",
                  foreground="#9fb1bf").pack(anchor="w", pady=12)

    def _settings_view(self):
        f = self.views["settings"]
        ttk.Label(f, text="Settings", font=("TkDefaultFont", 22, "bold")).pack(anchor="w")
        ttk.Label(f, text="Profile").pack(anchor="w", pady=(12, 4))
        ttk.Combobox(f, textvariable=self.profile, values=list(PROFILES),
                     state="readonly").pack(fill=X)
        ttk.Label(f, text="No external network, CDN or paid dependency is used.",
                  foreground="#9fb1bf").pack(anchor="w", pady=12)

    def show(self, name):
        for frame in self.views.values():
            frame.pack_forget()
        self.views[name].pack(fill=BOTH, expand=True)

    def pick_project(self):
        path = filedialog.askdirectory(title="Select NORTHBOUND project")
        if path:
            self.project.set(path)

    def _run(self, function, success):
        project = self.project.get().strip()
        if not project:
            messagebox.showerror("NORTHBOUND", "Select a project folder.")
            return
        self.cancel_event.clear()
        self.status.set("Running...")
        self.progress.set("10%")
        self.output.insert(END, "\nRunning...\n")

        def worker():
            try:
                result = function(Path(project), self.cancel_event)
                if self.cancel_event.is_set():
                    self.root.after(0, lambda: self._cancelled())
                else:
                    self.root.after(0, lambda: success(result))
            except (OSError, ValueError, KeyError, TypeError) as exc:
                self.root.after(0, lambda: self._error(exc))
        threading.Thread(target=worker, daemon=True).start()

    def cancel(self):
        self.cancel_event.set()
        self.status.set("Cancelling...")

    def _cancelled(self):
        self.status.set("Cancelled")
        self.progress.set("0%")
        self.output.insert(END, "\nCancelled.\n")

    def _error(self, exc):
        self.status.set("Error")
        self.progress.set("0%")
        self.output.insert(END, f"\nError: {type(exc).__name__}: {exc}\n")
        messagebox.showerror("NORTHBOUND", str(exc))

    def advanced(self):
        def run(path, cancel):
            return analyze_assets(path, self.profile.get(), workers=0, cancel_event=cancel)
        self._run(run, lambda result: self._show(result, "Advanced analysis complete"))

    def dashboard(self):
        def run(path, cancel):
            report = analyze_assets(path, self.profile.get(), workers=0, cancel_event=cancel)
            output = Path.home() / "northbound-dashboard.html"
            write(report, output)
            return {"written": str(output), "asset_count": report["asset_count"]}
        self._run(run, lambda result: self._show(result, "Dashboard written"))

    def benchmark(self):
        def run(path, cancel):
            if cancel.is_set():
                return {"cancelled": True}
            return benchmark(path, repeats=3, workers=0)
        self._run(run, lambda result: self._show(result, "Benchmark complete"))

    def _show(self, result, status):
        self.status.set(status)
        self.progress.set("100%")
        self.output.insert(END, "\n" + json.dumps(result, indent=2, ensure_ascii=True) + "\n")
        self.output.see(END)
        if "assets" in result:
            self._assets = result["assets"]
            self.apply_asset_filter()

    def apply_asset_filter(self):
        query = self.search.get().lower()
        category = self.category.get()
        for row in self.tree.get_children():
            self.tree.delete(row)
        for asset in self._assets:
            if query and query not in asset["path"].lower():
                continue
            if category != "all" and asset["category"] != category:
                continue
            self.tree.insert("", END, values=(asset["path"], asset["category"],
                                               asset["bytes"], asset["sha256"]))

    def sort_assets(self, column):
        rows = list(self.tree.get_children(""))
        rows.sort(key=lambda r: self.tree.set(r, column))
        for index, row in enumerate(rows):
            self.tree.move(row, "", index)

    def asset_detail(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            messagebox.showinfo("Asset", str(self.tree.item(item, "values")))

    def clear(self):
        self.output.delete("1.0", END)
        self.status.set("Ready")
        self.progress.set("0%")

    def mainloop(self):
        self.root.mainloop()


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args(argv)
    gui = NorthboundGui()
    if args.smoke:
        gui.root.update_idletasks()
        gui.root.destroy()
        return 0
    gui.mainloop()
    return 0


if __name__ == "__main__":
    main()
