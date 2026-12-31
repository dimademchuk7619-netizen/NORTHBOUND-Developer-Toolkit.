# 1.0.0rc8 release candidate

Stage 11 production validation adds controlled multi-agent handoff,
unsaved-editor session checkpoints/restart restore, security/dependency
audits, terminal shell hardening and batched incremental indexing.

Real paid AI provider tests require explicit permission and credentials.
Real Unreal Engine 5.8 / Blender 5.x runtime testing remains unavailable
without editor executables. i5-13420H / Intel UHD / 16 GB hardware remains
unverified. Windows/Linux Python 3.10/3.11 matrix and Windows runtime remain
unavailable in this validation environment.

This is a pre-release. Do not mark it stable.

# 1.0.0rc7 release candidate

Professional Stage 10.2 developer IDE with project explorer, multi-tab editor,
syntax highlighting, global search, Git integration/diff viewer, integrated
terminal, AI Studio, 20 agent roles, SQLite project memory, incremental indexing
and background workers. Stage 9 multi-provider AI intelligence remains included.
See CHANGELOG.md.

Stage 10.3 production validation added lazy explorer loading, explicit current
editor/selection context for confirmed external AI sends, next-match Find,
visible status, themed editors, SQLite Memory test, all-20-role coordination
plan, 8-provider mock API matrix and Xvfb GUI smoke. Full Python regression:
473 tests, 0 failures/errors, 3 skipped. 10k-file index: 10000 files in 0.422
seconds; process max RSS 33356 KB. A real 1400x900 Xvfb IDE screenshot is
included in docs/screenshots.

Upgrade: install from the repository root with `python -m pip install .`
(`pip install ./python` no longer works).

Not verified: real Unreal Engine, real Blender, the graphical clipboard on every system.
Multi-provider AI intelligence, controlled external-send confirmation,
secure API key storage, Project Memory, collaboration and code preview.
Professional IDE graphical smoke tests require a graphical display.
Real AI provider credentials/live connections were not verified; only mock API
integration was executed. Real Unreal Engine/Blender runtime testing remains
not verified.
This is a pre-release. Do not mark it stable.
