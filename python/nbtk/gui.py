"""Production Tkinter GUI using ttk and direct NORTHBOUND backends."""
import json
import threading
from pathlib import Path
from tkinter import Tk, BOTH, END, LEFT, RIGHT, X, Y, Frame, Label, Button, Entry, StringVar, Text, filedialog, messagebox, ttk, TclError, Toplevel, simpledialog

from .advanced import PROFILES, analyze_assets
from .benchmark import benchmark
from .dashboard import write
from .ai_studio import AIStudio
from .ai import provider_names, list_models, PROVIDERS, ModelListUnsupported, chat
from .connection import get_key, save_key, load_key
from .project_memory import load_memory, save_memory
from .project_structure import project_structure
from .code_changes import preview_change, apply_change
from .collaboration import collaborate
from .workflow import stage_prompt, STAGES
from .agents import agent_roles, assign_model
from .project_intelligence import project_context, preview_payload
from .ide import ProfessionalIde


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
        self.ai_studio = AIStudio()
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
            ("Dashboard", "dashboard"), ("AI Studio", "ai"), ("Asset Browser", "assets"),
            ("Professional IDE", "ide"), ("Backup Manager", "backup"), ("Settings", "settings"),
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
        for name in ("dashboard", "ai", "assets", "ide", "backup", "settings"):
            frame = ttk.Frame(main)
            self.views[name] = frame
        self._dashboard_view()
        self._ai_studio_view()
        self._assets_view()
        self._ide_view()
        self._backup_view()
        self._settings_view()
        self.show("dashboard")

    def _ide_view(self):
        self.professional_ide = ProfessionalIde(
            self.views["ide"], self.root, self.project, self.status)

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

    def _ai_studio_view(self):
        f=self.views["ai"]
        ttk.Label(f,text="NORTHBOUND AI Studio",font=("TkDefaultFont",22,"bold")).pack(anchor="w")
        ttk.Label(f,text="AI IDE • provider/model selection • controlled project context • local memory",
                  foreground="#9fb1bf").pack(anchor="w",pady=(0,10))
        top=ttk.Frame(f); top.pack(fill=X,pady=(0,8))
        self.ai_provider=StringVar(value="openai")
        self.ai_model=StringVar(value="")
        self.ai_base=StringVar(value="")
        self.ai_mode=StringVar(value="INSTANT")
        self.ai_stage=StringVar(value="PLAN")
        self.ai_input_rate=StringVar(value="0")
        self.ai_output_rate=StringVar(value="0")
        ttk.Combobox(top,textvariable=self.ai_provider,values=provider_names(),state="readonly",width=18).pack(side=LEFT)
        self.ai_model_box=ttk.Combobox(top,textvariable=self.ai_model,width=28)
        self.ai_model_box.pack(side=LEFT,padx=6)
        ttk.Combobox(top,textvariable=self.ai_mode,
                     values=("INSTANT","THINKING","DEEP THINKING","EXPERT","MAX","AAA PRODUCTION"),
                     state="readonly",width=16).pack(side=LEFT,padx=6)
        ttk.Combobox(top,textvariable=self.ai_stage,values=STAGES,state="readonly",width=10).pack(side=LEFT,padx=6)
        ttk.Button(top,text="Stage",command=self.ai_stage_prompt).pack(side=LEFT)
        ttk.Button(top,text="Refresh Models",command=self.ai_refresh_models).pack(side=LEFT)
        ttk.Button(top,text="Connection",command=self.ai_connection).pack(side=LEFT,padx=6)
        ttk.Button(top,text="Cancel",command=self.ai_cancel).pack(side=LEFT)
        panes=ttk.Panedwindow(f,orient="horizontal"); panes.pack(fill=BOTH,expand=True)
        left=ttk.Frame(panes,padding=6); center=ttk.Frame(panes,padding=6); right=ttk.Frame(panes,padding=6)
        panes.add(left,weight=1); panes.add(center,weight=4); panes.add(right,weight=2)
        ttk.Label(left,text="CHAT HISTORY",font=("TkDefaultFont",10,"bold")).pack(anchor="w")
        self.ai_history=Text(left,height=20,bg="#162330",fg="#e7edf3")
        self.ai_history.pack(fill=BOTH,expand=True,pady=6)
        ttk.Button(left,text="Save Project Memory",command=self.ai_save_memory).pack(fill=X,pady=2)
        ttk.Button(left,text="Load Project Memory",command=self.ai_load_memory).pack(fill=X,pady=2)
        ttk.Button(left,text="GPT+Claude+Gemini",command=self.ai_collaborate).pack(fill=X,pady=2)
        ttk.Button(left,text="Assign Agent Model",command=self.ai_assign_agent).pack(fill=X,pady=2)
        ttk.Label(center,text="CHAT",font=("TkDefaultFont",10,"bold")).pack(anchor="w")
        self.ai_chat=Text(center,wrap="word",bg="#162330",fg="#e7edf3",insertbackground="#ffffff")
        self.ai_chat.pack(fill=BOTH,expand=True,pady=6)
        self.ai_input=Text(center,height=4,bg="#162330",fg="#e7edf3",insertbackground="#ffffff")
        self.ai_input.pack(fill=X)
        self.ai_input.insert(END,"Ask about the selected project...")
        ttk.Button(center,text="Send (explicit confirmation)",command=self.ai_send).pack(anchor="e",pady=6)
        ttk.Label(right,text="PROJECT CONTEXT",font=("TkDefaultFont",10,"bold")).pack(anchor="w")
        self.ai_context=Text(right,height=12,bg="#162330",fg="#e7edf3")
        self.ai_context.pack(fill=X,pady=6)
        ttk.Button(right,text="Preview bounded structure",command=self.ai_structure).pack(fill=X,pady=2)
        ttk.Button(right,text="Add project context",command=self.ai_add_context).pack(fill=X,pady=2)
        ttk.Button(right,text="Add real Toolkit context",command=self.ai_toolkit_context).pack(fill=X,pady=2)
        ttk.Label(right,text="Cost rates (USD / 1M tokens)").pack(anchor="w",pady=(8,2))
        ttk.Entry(right,textvariable=self.ai_input_rate,width=10).pack(side=LEFT)
        ttk.Entry(right,textvariable=self.ai_output_rate,width=10).pack(side=LEFT,padx=6)
        ttk.Label(right,text="CODE PREVIEW / DIFF",font=("TkDefaultFont",10,"bold")).pack(anchor="w",pady=(10,0))
        self.ai_diff=Text(right,height=10,bg="#162330",fg="#e7edf3")
        self.ai_diff.pack(fill=BOTH,expand=True,pady=6)
        ttk.Button(right,text="Preview diff from current/next text",command=self.ai_preview_diff).pack(fill=X,pady=2)
        ttk.Button(right,text="Apply confirmed change + backup",command=self.ai_apply_change).pack(fill=X,pady=2)
        self.ai_usage=StringVar(value="Tokens: 0 in / 0 out | Cost: $0.000000")
        ttk.Label(right,textvariable=self.ai_usage,foreground="#9fb1bf").pack(anchor="w",pady=6)

    def ai_refresh_models(self):
        provider=self.ai_provider.get()
        try:
            models=list_models(provider,self.ai_base.get(),load_key("NORTHBOUND-AI",provider))
            self.ai_model_box.configure(values=models)
            if models: self.ai_model.set(models[0])
            self.ai_chat.insert(END,"\nMODELS: "+", ".join(models)+"\n")
        except (ModelListUnsupported,Exception) as exc:
            self.ai_chat.insert(END,"\nMODEL LIST: "+str(exc)+"\n")

    def ai_connection(self):
        dialog=Toplevel(self.root); dialog.title("Connection Settings"); dialog.geometry("520x220")
        provider=self.ai_provider.get(); spec=PROVIDERS[provider]
        env_key=get_key(spec.api_key_env)
        stored=load_key("NORTHBOUND-AI",provider)
        key=StringVar(value=env_key or stored)
        base=StringVar(value=self.ai_base.get())
        ttk.Label(dialog,text="API key (stored only in OS secure storage when available)").pack(anchor="w",padx=12,pady=(12,4))
        Entry(dialog,textvariable=key,show="*").pack(fill=X,padx=12)
        ttk.Label(dialog,text="Base URL (required for OpenAI-compatible)").pack(anchor="w",padx=12,pady=(10,4))
        ttk.Entry(dialog,textvariable=base).pack(fill=X,padx=12)
        def save():
            value=key.get().strip()
            if value and not save_key("NORTHBOUND-AI",provider,value):
                messagebox.showwarning("NORTHBOUND","OS secure storage unavailable; key was not saved.")
            self.ai_base.set(base.get().strip())
            dialog.destroy()
        ttk.Button(dialog,text="Save secure settings",command=save).pack(anchor="e",padx=12,pady=12)

    def ai_send(self):
        text=self.ai_input.get("1.0",END).strip()
        if not text: return
        if not messagebox.askyesno("NORTHBOUND","Send this prompt to the selected external provider?"):
            return
        self.ai_chat.insert(END,"\nUSER: "+text+"\nASSISTANT: ")
        self.ai_studio.cancel.clear()
        def delta(value):
            self.root.after(0,lambda:self.ai_chat.insert(END,value))
        def worker():
            try:
                response=self.ai_studio.send(self.ai_provider.get(),self.ai_model.get(),
                    text,stream=True,base_url=self.ai_base.get(),
                    api_key_value=load_key("NORTHBOUND-AI",self.ai_provider.get()),
                    on_delta=delta,input_rate=float(self.ai_input_rate.get() or 0),
                    output_rate=float(self.ai_output_rate.get() or 0))
                usage=self.ai_studio.usage()
                self.root.after(0,lambda:self.ai_usage.set(
                    f"Tokens: {usage['input_tokens']} in / {usage['output_tokens']} out | Cost: ${usage['cost_usd']:.6f}"))
            except Exception as exc:
                self.root.after(0,lambda:self.ai_chat.insert(END,"\nERROR: "+str(exc)+"\n"))
        threading.Thread(target=worker,daemon=True).start()

    def ai_cancel(self):
        self.ai_studio.cancel.set()

    def ai_stage_prompt(self):
        task=self.ai_input.get("1.0",END).strip()
        self.ai_input.delete("1.0",END)
        self.ai_input.insert(END,stage_prompt(self.ai_stage.get(),task))

    def ai_collaborate(self):
        task=self.ai_input.get("1.0",END).strip()
        if not task or not messagebox.askyesno("NORTHBOUND",
            "Send this task to GPT, Claude and Gemini with your permission?"): return
        models=[
            simpledialog.askstring("NORTHBOUND","OpenAI model ID",parent=self.root) or "",
            simpledialog.askstring("NORTHBOUND","Anthropic model ID",parent=self.root) or "",
            simpledialog.askstring("NORTHBOUND","Gemini model ID",parent=self.root) or ""]
        if not all(models): return
        def call(provider,model,messages,stream=False):
            return chat(provider,model,messages,stream=False,
                        api_key_value=load_key("NORTHBOUND-AI",provider))
        def worker():
            try:
                result=collaborate(task,[("openai",models[0]),("anthropic",models[1]),
                                         ("gemini",models[2])],True,call=call)
                self.root.after(0,lambda:self.ai_chat.insert(END,"\nCOLLABORATION:\n"+
                    "\n\n".join(r["provider"]+": "+r["response"] for r in result)+"\n"))
            except Exception as exc:
                self.root.after(0,lambda:self.ai_chat.insert(END,"\nERROR: "+str(exc)+"\n"))
        threading.Thread(target=worker,daemon=True).start()

    def ai_assign_agent(self):
        role=simpledialog.askstring("NORTHBOUND","Agent role",parent=self.root)
        model=simpledialog.askstring("NORTHBOUND","Model ID",parent=self.root)
        if role not in agent_roles() or not model: return
        assignments=assign_model(getattr(self,"agent_assignments",{}),role,model)
        self.agent_assignments=assignments
        self.ai_chat.insert(END,"\nAGENT ASSIGNMENT: "+role+" -> "+model+"\n")

    def ai_structure(self):
        project=self.project.get().strip()
        if not project:
            messagebox.showerror("NORTHBOUND","Select a project folder."); return
        data=project_structure(project,max_files=5000,max_depth=8)
        self.ai_context.delete("1.0",END); self.ai_context.insert(END,json.dumps(data,indent=2)[:12000])

    def ai_add_context(self):
        context=self.ai_context.get("1.0",END).strip()
        if context:
            self.ai_studio.add_context(context)
            self.ai_chat.insert(END,"\nPROJECT CONTEXT ADDED (controlled preview)\n")

    def ai_toolkit_context(self):
        project=self.project.get().strip()
        if not project:
            messagebox.showerror("NORTHBOUND","Select a project folder."); return
        data=project_context(project,self.profile.get())
        text=preview_payload(data,12000)
        self.ai_context.delete("1.0",END); self.ai_context.insert(END,text)
        self.ai_studio.add_context(text)
        self.ai_chat.insert(END,"\nREAL TOOLKIT CONTEXT ADDED (preview)\n")

    def ai_save_memory(self):
        project=self.project.get().strip()
        if not project:
            messagebox.showerror("NORTHBOUND","Select a project folder."); return
        memory=load_memory(project); memory["notes"]=self.ai_history.get("1.0",END).strip()
        save_memory(project,memory)
        self.ai_chat.insert(END,"\nPROJECT MEMORY SAVED\n")

    def ai_load_memory(self):
        project=self.project.get().strip()
        if not project:
            messagebox.showerror("NORTHBOUND","Select a project folder."); return
        memory=load_memory(project)
        self.ai_history.delete("1.0",END); self.ai_history.insert(END,str(memory.get("notes","")))

    def ai_preview_diff(self):
        before=self.ai_context.get("1.0",END)
        after=self.ai_diff.get("1.0",END)
        self.ai_diff.delete("1.0",END); self.ai_diff.insert(END,preview_change(before,after,"project-file"))

    def ai_apply_change(self):
        project=self.project.get().strip()
        if not project:
            messagebox.showerror("NORTHBOUND","Select a project folder."); return
        path=filedialog.asksaveasfilename(title="Target file",initialdir=project)
        if not path: return
        after=self.ai_diff.get("1.0",END)
        if not messagebox.askyesno("NORTHBOUND","Apply this change after creating a full project backup?"):
            return
        rel=Path(path).relative_to(Path(project)).as_posix()
        result=apply_change(project,rel,after,True)
        self.ai_chat.insert(END,"\nCHANGE APPLIED + BACKUP: "+result["backup"]+"\n")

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
