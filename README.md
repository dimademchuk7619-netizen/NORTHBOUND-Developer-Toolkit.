# NORTHBOUND Developer Toolkit

<p align="center">
  <img src="assets/northbound-banner.svg" alt="NORTHBOUND Developer Toolkit banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./actions/workflows/tests.yml"><img src="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./actions/workflows/tests.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit./releases"><img src="https://img.shields.io/badge/version-1.0.0rc4-blue.svg" alt="Version 1.0.0rc4"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776ab.svg" alt="Python 3.10 to 3.12">
  <img src="https://img.shields.io/badge/platform-Linux%20%7C%20Windows-lightgrey.svg" alt="Linux and Windows">
</p>

NORTHBOUND is an open-source, MIT-licensed toolkit for read-only project auditing, asset inventory, duplicate detection, texture budgeting, geometry/material/lighting analysis, safe backup and restore, BEFORE/AFTER comparison, and autonomous HTML dashboards.

> **Release candidate:** Version 1.0.0rc4 is not a stable release. Real Unreal Engine and Blender runtime testing has not yet been performed.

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
- [Українська версія README](README.uk.md)

## Important limitations

- Binary `.uasset` and `.umap` files are not parsed.
- Editor reports are required for detailed geometry, material, and lighting analysis.
- Real Unreal Engine and Blender runtime testing has not been performed.
- Health scores and texture estimates are heuristics, not performance measurements.

## Tests

```sh
python -m unittest discover -s tests -v
cd python && python -m unittest discover -s tests -v
```
