# NORTHBOUND Developer Toolkit

<p align="center">
  <img src="assets/northbound-banner.svg" alt="NORTHBOUND Developer Toolkit banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./actions/workflows/tests.yml"><img src="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./actions/workflows/tests.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./releases"><img src="https://img.shields.io/badge/version-1.0.0rc7-blue.svg" alt="Version 1.0.0rc7"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776ab.svg" alt="Python 3.10 to 3.12">
  <img src="https://img.shields.io/badge/platform-Linux%20%7C%20Windows-lightgrey.svg" alt="Linux and Windows">
</p>

NORTHBOUND is an open-source, MIT-licensed toolkit for read-only project auditing, asset inventory, duplicate detection, texture budgeting, geometry/material/lighting analysis, safe backup and restore, BEFORE/AFTER comparison, and autonomous HTML dashboards.

> **Release candidate:** Version 1.0.0rc7 is not a stable release. Real Unreal Engine and Blender runtime testing has not yet been performed.

## Installation

```sh
git clone https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit.git
cd NORTHBOUND-Developer-Toolkit
python -m pip install .
nbtk --version
```

Without installation:

```sh
./scripts/nbtk.sh --version
.\scripts\nbtk.ps1 --version
```

## Quick start

```sh
nbtk health /path/to/Project --config northbound.toml
nbtk inventory /path/to/Project
nbtk duplicates /path/to/Project
nbtk textures /path/to/Project --budget-mb 512 --max-size 4096
nbtk analyze editor-report.json
nbtk backup /path/to/Project /path/to/backups/project-1
nbtk verify /path/to/backups/project-1
nbtk restore /path/to/backups/project-1 /path/to/restored
nbtk compare before.json after.json
nbtk dashboard health.json -o health.html
nbtk export health.json --format csv -o health.csv
nbtk advanced /path/to/Project --profile HIGH --workers 4 --memory-limit-mb 256
nbtk geometry editor-report.json --polygon-budget 2500000
nbtk materials editor-report.json
nbtk lighting editor-report.json
nbtk diff before.json after.json
nbtk benchmark /path/to/Project --repeats 3
```

All commands emit JSON to stdout. `--copy` copies the result or error to the clipboard when supported. `--log-file` writes structured JSON Lines events.

## Stage 10.3 production validation (RC7 baseline)

RC7 includes the Professional IDE, 8-provider mock API integration, 20-agent
coordination planning, SQLite project memory, Git/diff, project indexing,
security boundaries and Xvfb GUI smoke validation.

Current local validation:

- Full Python regression: 473 tests, 0 failures/errors, 3 skipped.
- Stage 10 IDE: 9 tests, GUI smoke passed under Xvfb.
- 8 AI providers: mock API integration tests passed for OpenAI, Anthropic,
  Gemini, DeepSeek, Qwen, OpenRouter, Ollama and OpenAI-compatible.
- 20 agent roles: all roles assigned and coordinated in one bounded plan.
- 10k-file incremental index: 10000 files indexed in 0.422 seconds;
  process max RSS 33356 KB.
- Real screenshot: `docs/screenshots/stage10.3-ide-xvfb.png` (1400x900).

Mock API tests do not verify real provider credentials or live network
connections. Real Unreal Engine and Blender runtime testing remains outside
this validation.

## Stage 11 development validation

The current `feature/stage11-production-validation` branch adds:

- Official endpoint comparison for OpenAI, Anthropic, Gemini, DeepSeek, Qwen,
  OpenRouter, Ollama and OpenAI-compatible adapters.
- Explicit mock/real API test separation. Real paid API tests require explicit
  permission and credentials and have not been run.
- Controlled 20-agent handoff with model assignments, request/time/iteration
  limits and explicit confirmation.
- Atomic local session checkpoints that preserve full unsaved editor text,
  dirty state, open tabs and current tab; restart restore uses a global
  last-project pointer.
- Security audit, dependency audit, path/symlink checks, external transfer
  confirmation and integrated terminal shell hardening.
- Batched SQLite incremental indexing for large projects.

Current environment limitations:

- No real paid API credentials or permission were provided.
- No Unreal Editor or Blender executable was available.
- i5-13420H / Intel UHD / 16 GB RAM was unavailable; its optimization profile
  remains unverified.
- Tk display was unavailable for the current GUI smoke run; historical
  Xvfb smoke remains a separate RC7 validation result.
- No user/download/star/review statistics are claimed.

## Configuration

Create `northbound.toml`:

```toml
[nbtk]
budget_mb = 512
max_texture_size = 4096
max_shadow_lights = 4
max_material_slots = 4
log_file = "northbound.jsonl"
```

Use `nbtk --config northbound.toml health /path/to/Project`.

## Dashboard

The dashboard is a single offline HTML file. It has light/dark themes, responsive mobile layout, search, severity/category filters, statistics bars, problem categories, recommendations, and no external CDN or internet dependency.

## Supported platforms

- Python 3.10, 3.11, 3.12
- Linux and Windows CI
- Unreal Engine project audit inputs and Blender/Unreal editor reports
- No paid runtime dependencies

## Documentation

- [CLI reference](docs/cli.md)
- [Examples](docs/examples.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)
- [Stage 10.3 validation report](docs/STAGE10_3_VALIDATION.md)
- [Українська версія README](README.uk.md)

## Important limitations

- Binary `.uasset` and `.umap` files are not parsed.
- Editor reports are required for detailed geometry, material, and lighting analysis.
- Real Unreal Engine and Blender runtime testing has not been performed.
- Health scores and texture estimates are heuristics, not performance measurements.
- Direct library `chat()`/`AIStudio.send()` calls do not enforce a UI
  confirmation. Embedding applications must enforce confirmation at their
  boundary.
- Prompt-injection markers are warnings, not a complete defense.
- Integrated-terminal denylist is not a complete unsafe-command boundary.

## Tests

```sh
python -m unittest discover -s tests -v
cd python && python -m unittest discover -s tests -v
```
