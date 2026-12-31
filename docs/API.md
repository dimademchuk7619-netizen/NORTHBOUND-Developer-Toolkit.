# Python API

NORTHBOUND exposes Python modules under `nbtk`. This API is a release-candidate
surface; schemas may change before 1.0.0.

## Advanced analysis

```python
from nbtk.advanced import analyze_assets
report = analyze_assets("/path/to/project", profile="MEDIUM", workers=4)
```

`report["measurement_policy"]` distinguishes heuristic estimates.  
`report["potentially_unused"]` is a candidate list; never delete automatically.

## Geometry, material and lighting

```python
from nbtk.advanced import analyze_geometry, analyze_materials, analyze_lighting
geometry = analyze_geometry(editor_report, polygon_budget=1_000_000)
materials = analyze_materials(editor_report)
lighting = analyze_lighting(editor_report, max_shadow_lights=4)
```

## Cache

```python
from nbtk.cache import JsonCache
cache = JsonCache(".northbound-cache")
report = analyze_assets(root, profile="HIGH", cache=cache)
```

## Plugins

```python
from nbtk.plugins import load_plugins, run_plugins
plugins = load_plugins("/explicit/plugin/directory")
result = run_plugins("/explicit/plugin/directory", report)
```

Plugin contract:

```python
PLUGIN_API = "northbound-plugin-v1"
NAME = "Example"
def analyze(report):
    return {"findings": []}
```

Plugins are trusted Python code. Load only reviewed plugins from an explicit directory.

## Benchmark

```python
from nbtk.benchmark import benchmark
result = benchmark(root, repeats=3, workers=4)
```

Benchmark output contains real elapsed-time samples from the current machine.

## Desktop GUI

```python
from nbtk.gui import NorthboundGui
gui = NorthboundGui()
gui.mainloop()
```

The GUI uses Tkinter and direct backend functions. It does not add a GUI dependency.
