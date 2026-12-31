# Examples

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
