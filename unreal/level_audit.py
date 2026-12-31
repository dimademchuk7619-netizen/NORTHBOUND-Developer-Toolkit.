"""Read-only audit of loaded editor level actors. Run inside Unreal Editor."""
import json
from collections import Counter
import unreal

def audit_level():
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = subsystem.get_all_level_actors()
    classes = Counter()
    meshes = Counter()
    materials = Counter()
    missing_meshes = []
    lights = 0
    for actor in actors:
        classes[actor.get_class().get_name()] += 1
        lights += len(actor.get_components_by_class(unreal.LightComponent))
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = component.get_editor_property("static_mesh")
            if mesh is None:
                missing_meshes.append(actor.get_path_name())
            else:
                meshes[mesh.get_path_name()] += 1
            for index in range(component.get_num_materials()):
                material = component.get_material(index)
                if material:
                    materials[material.get_path_name()] += 1
    return {"actor_count": len(actors), "actor_classes": dict(classes),
            "light_components": lights, "mesh_component_usage": dict(meshes),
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
