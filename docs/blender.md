# Blender scene auditor

Run with Blender installed:

```sh
blender -b scene.blend -P blender/scene_audit.py
```

The report contains geometry checks per object (non-manifold and open edges, loose vertices, zero-area faces, n-gons, UV layers, unapplied scale), lights, scene object counts, base mesh polygons, unique mesh vertices, materials and image dimensions. It does not save or modify the scene. Counts exclude evaluated modifiers and geometry nodes; image dimensions are not GPU memory estimates.

Status: initial implementation; runtime verification in Blender is pending.
Use only trusted blend files and keep automatic script execution disabled.
Real Blender runtime testing is required before stable 1.0.0.
