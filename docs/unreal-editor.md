# Unreal Editor level audit

Enable the Python Editor Script Plugin, open a trusted level, and execute the script using the editor Python console:

```python
exec(open(r"C:\\path\\to\\unreal\\level_audit.py", encoding="utf-8").read())
```

The report covers loaded actors, static mesh component references, material slot usage, light components and components with missing meshes. It also records shadow, intensity and mobility settings per light and the blend mode of used materials (null when unavailable). On Windows it attempts to copy the JSON report using clip.exe. No scene changes are made.

Limitations: unloaded World Partition cells are not included. Counts are not draw calls, triangle counts, GPU timings or lighting quality measurements. Instanced mesh components are counted as components, not individual instances. Unreal Engine 5.8 runtime and clipboard encoding remain unverified. Real Unreal Editor runtime testing is required before stable 1.0.0.
