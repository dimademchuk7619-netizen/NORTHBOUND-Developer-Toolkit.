"""Run in Blender: blender -b scene.blend -P blender/scene_audit.py"""
import json
import bpy

def audit_scene():
    scene = bpy.context.scene
    meshes = [o for o in scene.objects if o.type == "MESH"]
    unique_meshes = {o.data.name: o.data for o in meshes}
    return {
        "blender_version": bpy.app.version_string,
        "scene": scene.name,
        "objects": len(scene.objects),
        "mesh_objects": len(meshes),
        "unique_meshes": len(unique_meshes),
        "base_polygons_instanced": sum(len(o.data.polygons) for o in meshes),
        "base_vertices_unique": sum(len(m.vertices) for m in unique_meshes.values()),
        "materials": len(bpy.data.materials),
        "images": [{"name": i.name, "width": i.size[0], "height": i.size[1], "packed": bool(i.packed_file)} for i in bpy.data.images],
    }

if __name__ == "__main__":
    print("NB_REPORT_BEGIN")
    print(json.dumps(audit_scene(), indent=2))
    print("NB_REPORT_END")
