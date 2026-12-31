# Professional IDE

The `nbtk` Professional IDE is a Tk desktop workspace for trusted local
projects. Launch it with:

```sh
nbtk ide
```

The IDE includes project explorer, multi-tab editor, syntax highlighting,
global search, Git/diff integration, integrated terminal, AI Studio,
20-agent planning, SQLite project memory, incremental indexing and
background workers.

## Safe workflow

1. Open a trusted project folder.
2. Review project explorer results before opening files.
3. Use local tools and project memory for ordinary analysis.
4. Confirm external AI sends explicitly.
5. Save editor text before closing or switching projects.
6. Use session checkpoints for restart recovery.

The IDE does not make untrusted project files safe. Malicious project files,
plugins or terminal commands can still be dangerous.

## Session recovery

Atomic local checkpoints preserve unsaved editor text, dirty state, open tabs,
current tab and project pointer. The global last-project pointer is used for
restart restore. Checkpoints are local state; they are not backups.

## External AI

External provider calls require explicit confirmation at the UI boundary.
Direct library `chat()`/`AIStudio.send()` calls do not enforce UI confirmation.
Embedding applications must enforce confirmation at their own boundary.

Real paid provider credentials/live connections are not verified by default.
Mock API tests verify adapter behavior, not provider credentials or network
availability.

## Verification status

The IDE has unit tests and historical Xvfb smoke validation. A graphical
display is required for current GUI smoke. Real provider credentials, real
Unreal Editor and real Blender remain separate verification tasks.
