# Blender scene auditor

Run with Blender installed:

```sh
blender -b scene.blend -P blender/scene_audit.py
```

The report contains scene object counts, base mesh polygons, unique mesh vertices, materials and image dimensions. It does not save or modify the scene. Counts exclude evaluated modifiers and geometry nodes; image dimensions are not GPU memory estimates.

Status: initial implementation; runtime verification in Blender is pending. Use only trusted blend files and keep automatic script execution disabled.
