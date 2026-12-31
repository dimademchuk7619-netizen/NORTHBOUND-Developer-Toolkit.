# Examples

BEFORE/AFTER:
```sh
nbtk health Project > before.json
# make your changes
nbtk health Project > after.json
nbtk compare before.json after.json > diff.json
nbtk dashboard diff.json -o diff.html
```

Blender scene (needs Blender):
```sh
blender -b scene.blend -P blender/scene_audit.py > scene.log
nbtk analyze scene.log > scene.json
```

Unreal level: run `unreal/level_audit.py` in the editor (see [unreal-editor](unreal-editor.md)),
save the logged report to `level.log`, then `nbtk analyze level.log`.
