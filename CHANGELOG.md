# Changelog

## 1.0.0rc8 (unreleased)

### Added
- Stage 11 production validation and security audit.
- Controlled 20-agent handoff with explicit confirmation and request/time/
  iteration limits.
- Atomic local session checkpoints and restart restore for unsaved editor
  text, open tabs, dirty state and current tab.
- Security and dependency audit reports.
- Open-source support application materials.
- Batched SQLite incremental indexing.

### Changed
- Gemini system messages now become top-level `systemInstruction`.
- Hosted Ollama API keys now use Authorization Bearer.
- Anthropic API version header updated to `2026-10-21`.
- Integrated terminal uses `shell=False` with `shlex.split` and unsafe command
  denylist.
- Target version is 1.0.0rc8.

### Not verified
- Real paid AI provider calls without explicit permission/credentials.
- Real Unreal Engine 5.8 / Blender 5.x editor runtime.
- i5-13420H / Intel UHD / 16 GB hardware profile.
- Windows/Linux Python 3.10/3.11 matrix and Windows runtime.

## 1.0.0rc7 (unreleased)

### Added
- Professional Stage 10.2 developer IDE with project explorer, multi-tab editor,
  syntax highlighting, global search, Git integration/diff viewer, terminal,
  AI Studio, 20 agent roles, SQLite project memory, incremental indexing and
  background workers.
- New/close tab controls, clickable global search results, untracked-file diff,
  workspace settings reload, symlink-safe explorer and stale-index cleanup.

### Changed
- Target version is 1.0.0rc7.
- Full project search and incremental indexing no longer stop at the prior
  2000-file/5000-file caps.

### Stage 10.3 production validation
- Lazy project explorer removes the prior 500-entry-per-directory and depth-8
  limits; directories load on demand and symlinks are excluded.
- AI Send now includes selected text or current editor context after explicit
  external-send confirmation.
- Find advances to the next match and wraps to the first match.
- Visible status label, themed editor/line-number widgets and SQLite Memory
  save/load test added.
- 8-provider mock API matrix, all 20 agent roles in a bounded coordination plan,
  Xvfb GUI smoke and real 1400x900 IDE screenshot validation.
- Full Python regression: 473 tests, 0 failures/errors, 3 skipped.
- 10k-file incremental index: 10000 files in 0.422 seconds; process max RSS
  33356 KB. Real provider credentials/live connections remain unverified.

## 1.0.0rc6 (unreleased)
 - Multi-provider AI adapter and AI Studio.
 - GPT/Claude/Gemini collaboration, workflow stages, Project Memory.
 - Secure key storage, bounded project context, code preview/backup.
 - 450-test mock/security/regression matrix.

## 1.0.0rc5

### Added
- Professional ttk Desktop GUI with sidebar, dashboard, asset browser,
  backup manager, settings, tables, search, filter, sorting, progress,
  cancellation and error handling.
- Windows EXE workflow for GUI/CLI entry points, portable ZIP and SHA-256.
- Reproducible sequential/parallel performance suite for 100/1000/10000 files.
- Cache freshness validation after file changes.
- Plugin execution confirmation warning.
- CycloneDX SBOM generation.
- Unreal/Blender synthetic fixtures and real-editor validation scenarios.
- Architecture/security audit and release integrity checklist.

### Changed
- Target version is 1.0.0rc5.
- Advanced cache keys include project state fingerprint.
- Parallel scan supports cancellation event.
- Plugin listing does not execute plugin code.

## 1.0.0rc4

### Added
- Desktop Tkinter GUI with real advanced analysis, dashboard and benchmark actions.
- Explicit-directory plugin API and CLI.
- Demo project, Quick Start, API docs and plugin docs.
- Windows EXE PyInstaller spec/workflow.
- Reproducible benchmark fixture runner.
- Dependency license audit.
- Release checklist and open-source impact document.
- ROADMAP through 2.0.

### Changed
- `nbtk-gui` script entry point.

## 1.0.0rc3

### Added
- Advanced Asset Analyzer with profiles LOW/MEDIUM/HIGH/ULTRA/AAA.
- Geometry/polygon, texture/VRAM, material, lighting and dependency analysis.
- Potentially-unused resource candidates without deletion.
- Controlled parallel scanning, bounded file scan and JSON cache.
- Real local benchmark suite with elapsed-time samples.
- Extended BEFORE/AFTER diff reports.
- Desktop GUI architecture contract.
- Advanced dashboard sections for assets/dependencies/potentially-unused.

### Changed
- Target version is 1.0.0rc3.
- Blender reports include report schema and polygon count.
- Unreal reports include report schema and integration label.

## 1.0.0rc2

### Added
- Professional branding assets and English/Ukrainian README.
- TOML configuration, structured JSON Lines logging, JSON/CSV report export.
- Asset inventory command.
- Responsive autonomous dashboard with themes, filters, category labels, statistics chart, and mobile layout.
- Open-source Code of Conduct and Roadmap.

### Fixed
- Hardened manifest SHA-256, size, path, directory and duplicate validation.
- Config errors are reported without traceback.
- Setuptools license metadata uses SPDX string and license-files.

### Changed
- Target version is 1.0.0rc2.
- Python 3.10 TOML support uses conditional tomli dependency.
- CLI configuration can control texture budget, texture size, shadow and material limits.

## 1.0.0rc1

### Added
- CLI: audit, duplicates, textures, analyze, backup, verify, restore, dashboard, --copy.
- Texture budget estimate; material, lighting and geometry analysis with recommendations.
- Launchers, clipboard support, Python 3.11 CI, install smoke tests.

### Fixed
- Backup could succeed for names that restore then rejected.
- Backup could silently skip folders it was not allowed to read.
- Interrupted backup or restore could leave a partial destination.
- Empty folders were lost.
- Compare ignored lists and added or removed keys.
- Malformed `.uproject` module entries caused a traceback.

### Changed
- Packaging moved from `python/pyproject.toml` to the repository root: use `pip install .`.
- Manifest stays at version 1 with optional new keys.
