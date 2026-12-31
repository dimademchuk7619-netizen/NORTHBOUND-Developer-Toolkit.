# NORTHBOUND Developer Toolkit

<p align="center">
  <img src="assets/northbound-banner.svg" alt="NORTHBOUND Developer Toolkit banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./actions/workflows/tests.yml"><img src="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./actions/workflows/tests.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./releases"><img src="https://img.shields.io/badge/version-1.0.0rc8-blue.svg" alt="Version 1.0.0rc8"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776ab.svg" alt="Python 3.10 to 3.12">
  <img src="https://img.shields.io/badge/platform-Linux%20%7C%20Windows-lightgrey.svg" alt="Linux and Windows">
</p>

NORTHBOUND is an open-source, MIT-licensed toolkit for read-only project auditing, asset inventory, duplicate detection, texture budgeting, geometry/material/lighting analysis, safe backup and restore, BEFORE/AFTER comparison, and autonomous HTML dashboards.

> **Release candidate:** Version 1.0.0rc8 is not a stable release. Real Unreal Engine and Blender runtime testing has not yet been performed. Do not publish 1.0.0 stable until both editor runtimes are verified.

## Installation

```sh
git clone https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit.git
cd NORTHBOUND-Developer-Toolkit
python -m pip install .
nbtk --version
```

For a source checkout without installing:

```sh
./scripts/nbtk.sh --version
.\scripts\nbtk.ps1 --version
```

Python 3.10-3.12 is supported. See [installation guide](docs/install.md)
for Windows/Linux, virtual environments, editable installs, source wrappers,
portable Windows EXE and troubleshooting.

## Quick start

```sh
nbtk health demo_project
nbtk inventory demo_project
nbtk duplicates demo_project
nbtk advanced demo_project --profile MEDIUM
nbtk dashboard demo_report.json -o demo.html
```

`demo_project` is placeholder data, not a real Unreal Engine project.
The demo is safe to scan. Full commands and reproducible expected output are
documented in [Quick Start](QUICK_START.md) and [demo project](demo_project/README.md).
All commands emit JSON to stdout. `--copy` copies the result or error to the
clipboard when supported. `--log-file` writes structured JSON Lines events.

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

- [Product page](https://dimademchuk7619-netizen.github.io/NORTHBOUND-Developer-Toolkit/)
- [Installation guide](docs/install.md)
- [Quick Start](QUICK_START.md)
- [CLI reference](docs/cli.md)
- [Professional IDE](docs/ide.md)
- [Desktop GUI](docs/gui.md)
- [Unreal Editor audit](docs/unreal-editor.md)
- [Blender scene audit](docs/blender.md)
- [Examples](docs/examples.md)
- [FAQ](docs/faq.md)
- [Feedback](docs/feedback.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)
- [Stage 10.3 validation report](docs/STAGE10_3_VALIDATION.md)
- [Українська версія README](README.uk.md)
- [Public launch materials](docs/public-launch.md)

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
