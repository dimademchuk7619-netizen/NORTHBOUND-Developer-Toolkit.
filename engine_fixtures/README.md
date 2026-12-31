# Engine validation fixtures

These fixtures are synthetic JSON scenarios for automated schema checks.
They do not prove real Unreal Engine or Blender behavior.

Real editor validation scenarios:

1. Open a trusted test project.
2. Run `unreal/level_audit.py` inside Unreal Editor or
   `blender/scene_audit.py` in Blender.
3. Save the marked report.
4. Run `nbtk analyze report.log`.
5. Record editor version, OS, project path, result and unexpected behavior.
