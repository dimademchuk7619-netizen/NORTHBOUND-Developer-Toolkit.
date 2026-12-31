# Quick Start

## 1. Install

Use Python 3.10-3.12.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell:
# .\.venv\Scripts\Activate.ps1
python -m pip install .
nbtk --version
```

For source wrappers without installation:

```sh
./scripts/nbtk.sh --version
.\scripts\nbtk.ps1 --version
```

See [installation guide](docs/install.md) for editable installs,
Windows/Linux troubleshooting and portable Windows EXE.

## 2. Run the safe demo

```sh
nbtk health demo_project
nbtk inventory demo_project
nbtk duplicates demo_project
nbtk advanced demo_project --profile MEDIUM
```

`demo_project` contains placeholder text files with asset-like suffixes.
It is not a real Unreal Engine project and must not be opened in Unreal
Editor. Reproducible expected output is in [demo_project/expected](demo_project/expected).

## 3. Create a dashboard

```sh
nbtk health demo_project > demo_report.json
nbtk dashboard demo_report.json -o demo.html
```

Open `demo.html` in a browser. The dashboard is a standalone offline file.

## 4. Scan a real project

```sh
nbtk health /path/to/Project
nbtk inventory /path/to/Project
nbtk duplicates /path/to/Project
nbtk textures /path/to/Project --budget-mb 512 --max-size 4096
nbtk advanced /path/to/Project --profile HIGH --workers 4 --memory-limit-mb 256
```

Use trusted project folders only. Binary `.uasset` and `.umap` files are not
parsed. Detailed geometry/material/lighting analysis requires editor reports.

## 5. Desktop GUI

```sh
nbtk-gui
```

Select a project folder, choose a profile, then run Advanced Analysis,
Dashboard or Benchmark. Dashboard writes `~/northbound-dashboard.html`.

## 6. Safe backup

```sh
nbtk backup /path/to/Project /path/to/backups/project-1
nbtk verify /path/to/backups/project-1
nbtk restore /path/to/backups/project-1 /path/to/restored
```

Close the editor before backup. Restore only trusted backups.

## 7. Next steps

- [CLI reference](docs/cli.md)
- [Professional IDE](docs/ide.md)
- [Desktop GUI](docs/gui.md)
- [Unreal Editor audit](docs/unreal-editor.md)
- [Blender scene audit](docs/blender.md)
- [FAQ](docs/faq.md)
- [Feedback](docs/feedback.md)
