# NORTHBOUND-Developer-Toolkit.
Open-source developer toolkit for Unreal Engine, Blender, game asset auditing, optimization and production automation.

## Quick start
Requires Python 3.10+.

```sh
python -m northbound_toolkit.audit /path/to/project
python -m unittest discover -s tests
```

The audit counts Unreal assets and maps and reports their combined size. It is read-only and does not require Unreal Editor. Binary asset inspection and Blender integration are not yet supported.

## Duplicate analysis
```sh
python -m northbound_toolkit.duplicates /path/to/project/Content
```
Identifies byte-identical files using SHA-256. No files are deleted. Identical bytes do not necessarily imply interchangeable Unreal assets.

## Development status
The Stage 3 RC development archive passed 30 local Linux unit tests. That archive is not yet synchronized with this repository. The modules currently published here are earlier prototypes. Real Unreal Editor, Blender and Windows validation remains pending. No production-readiness guarantee is made.
