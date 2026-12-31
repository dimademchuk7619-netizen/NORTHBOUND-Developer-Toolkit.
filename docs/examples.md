# Examples

## Stage 6 advanced analysis

```sh
nbtk advanced /path/to/Project --profile HIGH --workers 4 --memory-limit-mb 256
nbtk advanced /path/to/Project --profile AAA --cache .northbound-cache
nbtk geometry editor-report.json --polygon-budget 2500000
nbtk materials editor-report.json
nbtk lighting editor-report.json --max-shadow-lights 6
nbtk diff before.json after.json
nbtk benchmark /path/to/Project --repeats 5 --workers 4
nbtk gui-architecture
```

Advanced asset estimates are heuristics. Geometry, material and lighting values
come from editor reports. Benchmark output contains real elapsed-time samples
from the current machine and does not imply cross-machine performance.

## Project health and dashboard

```sh
nbtk health /path/to/Project > before.json
nbtk dashboard before.json -o health.html
nbtk export before.json --format csv -o health.csv
```

## BEFORE/AFTER

```sh
nbtk health /path/to/Project > before.json
# Make project changes.
nbtk health /path/to/Project > after.json
nbtk compare before.json after.json > diff.json
nbtk dashboard diff.json -o diff.html
```

## Asset inventory and duplicates

```sh
nbtk inventory /path/to/Project
nbtk duplicates /path/to/Project
nbtk textures /path/to/Project --budget-mb 512 --max-size 4096
```

## Safe backup and restore

```sh
nbtk backup /path/to/Project /path/to/backups/project-1
nbtk verify /path/to/backups/project-1
nbtk restore /path/to/backups/project-1 /path/to/restored
```

## Configuration and logging

```sh
nbtk --config northbound.toml --log-file northbound.jsonl health /path/to/Project
```

## Blender scene

```sh
blender -b scene.blend -P blender/scene_audit.py > scene.log
nbtk analyze scene.log
```

## Unreal editor report

Run `unreal/level_audit.py` in the editor, save the logged report, then:

```sh
nbtk analyze level.log
```
