"""Read-only audit of loaded editor level actors. Run inside Unreal Editor."""
import json
from collections import Counter
import unreal

def _property(obj, name):
    """Return None instead of failing when an engine version lacks a property."""
    try:
        return obj.get_editor_property(name)
    except Exception:  # Unreal raises a bare Exception for unknown properties
        return None


def _text(value):
    return None if value is None else str(value)


def audit_level():
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = subsystem.get_all_level_actors()
    classes = Counter()
    meshes = Counter()
    materials = Counter()
    missing_meshes = []
    lights = []
    materials_detail = {}
    for actor in actors:
        classes[actor.get_class().get_name()] += 1
        for light in actor.get_components_by_class(unreal.LightComponent):
            lights.append({"actor": actor.get_path_name(),
                           "cast_shadows": _property(light, "cast_shadows"),
                           "intensity": _property(light, "intensity"),
                           "mobility": _text(_property(light, "mobility"))})
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = component.get_editor_property("static_mesh")
            if mesh is None:
                missing_meshes.append(actor.get_path_name())
            else:
                meshes[mesh.get_path_name()] += 1
            for index in range(component.get_num_materials()):
                material = component.get_material(index)
                if material:
                    path = material.get_path_name()
                    materials[path] += 1
                    if path not in materials_detail:
                        base = material.get_base_material()
                        materials_detail[path] = {
                            "blend_mode": _text(_property(base, "blend_mode")) if base else None}
    for path, info in materials_detail.items():
        info["slots"] = materials[path]
    return {"report_schema": "northbound-unreal-v1",
            "integration": "Unreal Editor Python API",
            "actor_count": len(actors), "actor_classes": dict(classes),
            "light_components": len(lights), "lights": lights,
            "materials_detail": materials_detail, "mesh_component_usage": dict(meshes),
            "material_slot_usage": dict(materials),
            "missing_static_mesh_components": missing_meshes}

if __name__ == "__main__":
    report = json.dumps(audit_level(), indent=2)
    unreal.log("NB_REPORT_BEGIN\n" + report + "\nNB_REPORT_END")
    try:
        import subprocess
        import sys
        if sys.platform == "win32":
            subprocess.run(["clip.exe"], input=report.encode("utf-16le"), check=True)
            unreal.log("NORTHBOUND: clipboard export completed")
    except (OSError, subprocess.SubprocessError) as exc:
        unreal.log_warning("Clipboard export failed: " + str(exc))
