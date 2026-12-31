"""Run in Blender: blender -b scene.blend -P blender/scene_audit.py"""
import json
from collections import Counter

try:
    import bpy
except ImportError:  # allows the pure geometry math to be unit tested
    bpy = None


def mesh_metrics(mesh):
    """Topology counts for base mesh data (modifiers are not evaluated)."""
    edge_faces = Counter()
    for polygon in mesh.polygons:
        edge_faces.update(tuple(sorted(key)) for key in polygon.edge_keys)
    used = {index for edge in mesh.edges for index in edge.vertices}
    return {
        "report_schema": "northbound-blender-v1",
        "integration": "Blender Python API",
        "non_manifold_edges": sum(1 for n in edge_faces.values() if n > 2),
        "open_edges": sum(1 for n in edge_faces.values() if n == 1),
        "loose_vertices": len(mesh.vertices) - len(used),
        "degenerate_faces": sum(1 for p in mesh.polygons if p.area <= 1e-12),
        "ngons": sum(1 for p in mesh.polygons if len(p.vertices) > 4),
        "uv_layers": len(mesh.uv_layers),
    }


def geometry(objects):
    return [dict(mesh_metrics(o.data), name=o.name, material_slots=len(o.material_slots),
                 unapplied_scale=any(abs(axis - 1.0) > 1e-5 for axis in o.scale))
            for o in objects]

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
        "polygon_count": sum(len(o.data.polygons) for o in meshes),
        "base_vertices_unique": sum(len(m.vertices) for m in unique_meshes.values()),
        "geometry": geometry(meshes),
        "lights": [{"name": o.name, "type": o.data.type, "energy": o.data.energy,
                    "cast_shadows": bool(o.data.use_shadow)}
                   for o in scene.objects if o.type == "LIGHT"],
        "materials": len(bpy.data.materials),
        "images": [{"name": i.name, "width": i.size[0], "height": i.size[1], "packed": bool(i.packed_file)} for i in bpy.data.images],
    }

if __name__ == "__main__":
    print("NB_REPORT_BEGIN")
    print(json.dumps(audit_scene(), indent=2))
    print("NB_REPORT_END")
