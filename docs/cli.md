# CLI reference

`nbtk [global options] <command> [command options]`

Global options:

- `--version`: print version.
- `--copy`: copy JSON result or error to clipboard where supported.
- `--config PATH`: load `[nbtk]` TOML configuration.
- `--log-file PATH`: write JSON Lines structured events.

Output is JSON on stdout. Exit codes: 0 success, 1 error, 2 failed verify, 130 interrupted.

| Command | Purpose |
|---|---|
| `health ROOT` | Project health score, findings and recommendations |
| `advanced ROOT [--profile PROFILE] [--workers N] [--max-files N] [--memory-limit-mb N] [--cache DIR]` | Advanced asset/dependency/unused/VRAM analysis |
| `geometry REPORT [--polygon-budget N]` | Geometry/polygon report |
| `materials REPORT` | Material report |
| `lighting REPORT [--max-shadow-lights N]` | Lighting report |
| `diff BEFORE AFTER` | Extended BEFORE/AFTER report |
| `benchmark ROOT [--repeats N] [--workers N]` | Real local elapsed-time samples |
| `gui-architecture` | Future desktop GUI backend contract |
| `performance ROOT [--workers N] [--repeats N]` | Real sequential/parallel scan and memory samples |
| `plugins DIRECTORY [--run --confirm --report REPORT]` | Discover/run explicit trusted plugins |
| `audit ROOT` | Read-only asset count and byte size |
| `duplicates ROOT` | Byte-identical files; nothing is deleted |
| `textures ROOT [--budget-mb N] [--max-size N]` | PNG/JPEG/TGA estimated budget |
| `analyze REPORT` | Unreal level or Blender scene report |
| `compare BEFORE AFTER` | Numeric changes, added and removed entries |
| `dashboard REPORT -o FILE` | Standalone offline HTML; never overwrites |
| `export REPORT --format json\|csv -o FILE` | JSON or flattened CSV export |
| `backup SOURCE DEST` | Atomic staged backup with SHA-256 manifest |
| `verify BACKUP` | Missing, corrupted, linked or unlisted files |
| `restore BACKUP DEST` | Verify and restore into a new destination |

Use `nbtk --help` and `nbtk <command> --help` for the exact options in the
installed version. The table summarizes RC8 commands. `advanced` includes
category/extension inventory data; `audit` reports asset count and bytes.

## TOML configuration

```toml
[nbtk]
budget_mb = 512
max_texture_size = 4096
max_shadow_lights = 4
max_material_slots = 4
log_file = "northbound.jsonl"
```

Use `nbtk --config northbound.toml health /path/to/Project`. CLI options take precedence.

## Backup notes

- Close the editor first. A file changing during copy aborts backup.
- Work is staged in `.NAME.partial-*` next to destination and removed on errors/Ctrl+C.
- Links, special files and names that cannot be restored on Windows are rejected.
- SHA-256 detects corruption; it does not prove authorship.
- Restore only trusted backups.
