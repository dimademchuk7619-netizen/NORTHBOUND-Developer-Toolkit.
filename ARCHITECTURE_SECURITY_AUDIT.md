# Architecture and Security Audit

## Scope

This audit covers RC3-to-Stage7 changes: Desktop GUI, plugin loader, demo
project, Windows EXE preparation, benchmark runner, filesystem operations,
CLI, report rendering, packaging and dependency surface.

## Architecture

- CLI and GUI call direct Python backend functions.
- Tkinter GUI has no third-party GUI dependency.
- Plugin loader accepts only an explicit directory and `.py` files.
- Plugins are trusted Python code; no sandbox is claimed.
- Advanced analysis is read-only and emits heuristic/measurement labels.
- Backup/restore remains staged and publishes only after success.
- Dashboard remains a standalone offline HTML file.
- Windows EXE build is prepared through PyInstaller workflow.

## Security findings

### Positive controls

- No paid runtime dependency.
- No network client or external CDN in dashboard.
- HTML escaping and CSP remain enforced.
- Backup rejects links/junctions/special files and unsafe names.
- Restore verifies SHA-256 before copy.
- Plugin API validates `PLUGIN_API`, `NAME` and `analyze`.
- Plugin directory is explicit; recursive discovery is disabled.
- GUI catches expected OSError/ValueError/KeyError/TypeError.
- Benchmark and advanced scan are local-only.

### Residual risks

- Plugins can access the same filesystem/process permissions as the user.
- Plugin code is not sandboxed.
- Tkinter GUI has no native OS code signing.
- Windows EXE build output requires signing/reputation handling before distribution.
- Editor scripts run inside Unreal/Blender and require trusted project/script review.
- `except Exception` remains in Unreal `_property` because Unreal raises a bare
  Exception for unknown properties; it is intentionally narrow to property lookup.
- Demo project contains placeholder files, not real engine assets.

## Recommendations

- Sign Windows EXE before broad distribution.
- Add plugin hash/manifest verification before stable plugin API.
- Add optional plugin allowlist.
- Add subprocess isolation for future external analyzer plugins.
- Continue threat-modeling editor scripts and untrusted project files.
- Re-run dependency license scanner before each release.
