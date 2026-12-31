# CLI reference

`nbtk [--copy] <command>`. `--copy` goes before the command. Output is JSON on stdout.
Exit codes: 0 success, 1 error, 2 invalid usage or failed `verify`, 130 interrupted.

| Command | Purpose |
|---|---|
| `health ROOT` | Score, findings and recommendations for one `.uproject` folder |
| `audit ROOT` | Asset count and size |
| `duplicates ROOT` | Byte-identical files (nothing is deleted) |
| `textures ROOT [--budget-mb 512] [--max-size 4096]` | PNG, JPEG, TGA estimate (RGBA8 with mips, before engine compression) |
| `analyze REPORT` | Level or scene report (JSON or a log with NB_REPORT markers) |
| `compare BEFORE AFTER` | Numeric changes, added and removed entries |
| `dashboard REPORT -o FILE` | Offline HTML page; never overwrites |
| `backup SOURCE DEST` | Copy with SHA-256 manifest; DEST must not exist |
| `verify BACKUP` | Report missing, corrupted, linked or unlisted files |
| `restore BACKUP DEST` | Verify, then restore into a new DEST |

## Backup notes
- Close the editor first. A file that changes while being copied aborts the backup.
- Work is staged in `.NAME.partial-*` next to the destination. It is removed on errors and Ctrl+C.
  After a power loss or a killed process, delete the leftover folder yourself.
- Links, special files and names that cannot be restored on Windows are rejected.
- SHA-256 detects corruption. It does not prove who created a backup, so restore only trusted ones.
- The existence check and final rename are not one atomic step; do not run two jobs on one DEST.
