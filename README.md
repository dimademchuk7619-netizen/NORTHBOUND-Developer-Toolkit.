# NORTHBOUND-Developer-Toolkit.

Open-source (MIT) auditing and safe backup tools for Unreal Engine and Blender projects.
Version 1.0.0rc1, a release candidate. Python 3.10+, no third-party runtime dependencies.

## Install
```sh
python -m pip install .
nbtk --version
```
Without installing: `scripts/nbtk.sh ...` (Linux) or `.\scripts\nbtk.ps1 ...` (Windows).
The launchers copy each result or error to the clipboard. This replaces the clipboard content;
set `NBTK_NO_COPY=1` to turn it off.

## Use
```sh
nbtk health /path/to/Project > health.json
nbtk dashboard health.json -o health.html
nbtk backup /path/to/Project /backups/project-1
nbtk verify /backups/project-1
nbtk restore /backups/project-1 /tmp/restored
```
See [CLI reference](docs/cli.md) and [examples](docs/examples.md).

## What it does not do
- It does not parse binary `.uasset` or `.umap` files.
- Level, material and lighting analysis needs a report exported inside Unreal or Blender.
- Editor scripts have not been verified in a real Unreal Engine or Blender runtime.
- The health score and texture estimate are heuristics, not performance measurements.

## Tests
```sh
python -m unittest discover -s tests
cd python && python -m unittest discover -s tests
```
