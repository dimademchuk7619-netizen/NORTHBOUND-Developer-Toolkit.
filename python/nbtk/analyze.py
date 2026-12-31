"""Turn Unreal level or Blender scene JSON reports into findings."""
import json
from pathlib import Path

from .rules import finding

ADVICE = {
    "FILE_LARGE": "Review whether this large file needs to be this size.",
    "MODULE_NO_BUILD_FILE": "Add the Build.cs file or remove the module from the .uproject.",
    "NO_DEFAULT_ENGINE_INI": "Check that project settings were committed.",
    "ENGINE_VERSION": "This toolkit targets Unreal Engine 5.8; verify compatibility.",
    "NO_MAPS": "Confirm that the Content folder is complete.",
    "DUPLICATE_PLUGIN": "Keep one entry per plugin in the .uproject.",
    "TEXTURE_OVERSIZE": "Consider a smaller source or a lower maximum texture size.",
    "TEXTURE_NPOT": "Power-of-two dimensions are usually safer for mips and streaming.",
    "TEXTURE_BUDGET": "Reduce the largest textures first.",
    "MISSING_MESH": "Assign a mesh or remove the empty component.",
    "MATERIAL_SLOTS": "Merge material slots where the art direction allows.",
    "MATERIAL_TRANSLUCENT": "Profile overdraw; translucency is often costly on integrated GPUs.",
    "SHADOW_LIGHTS": "Disable shadows on minor lights, then profile.",
    "MOVABLE_LIGHTS": "Use stationary or static lights where nothing moves.",
    "NON_MANIFOLD": "Inspect edges shared by more than two faces.",
    "OPEN_EDGES": "Check for holes if the mesh should be closed.",
    "LOOSE_VERTICES": "Delete unconnected vertices.",
    "DEGENERATE_FACES": "Dissolve zero-area faces.",
    "NGONS": "Triangulate or clean n-gons before export if shading breaks.",
    "NO_UV": "Unwrap the mesh before texturing or baking.",
    "UNAPPLIED_SCALE": "Apply scale before export.",
}


def analyze(report, max_shadow_lights=4, max_material_slots=4):
    if not isinstance(report, dict):
        raise ValueError("Report must be a JSON object")
    findings = []

    def add(severity, code, subject, message):
        findings.append(finding(severity, code, subject, message))

    for name in report.get("missing_static_mesh_components", []):
        add("error", "MISSING_MESH", name, "Static mesh component without a mesh")
    for name, info in report.get("materials_detail", {}).items():
        if "TRANSLUCENT" in str(info.get("blend_mode", "")).upper():
            add("info", "MATERIAL_TRANSLUCENT", name, f"Used in {info.get('slots', 0)} slots")
    lights = report.get("lights", [])
    shadowed = sum(1 for light in lights if light.get("cast_shadows"))
    if shadowed > max_shadow_lights:
        add("warning", "SHADOW_LIGHTS", "level", f"{shadowed} shadow-casting lights")
    movable = sum(1 for light in lights if "MOVABLE" in str(light.get("mobility", "")).upper())
    if movable > max_shadow_lights:
        add("info", "MOVABLE_LIGHTS", "level", f"{movable} movable lights")
    for mesh in report.get("geometry", []):
        name = mesh.get("name", "?")
        for key, severity, code in (("non_manifold_edges", "warning", "NON_MANIFOLD"),
                                    ("open_edges", "info", "OPEN_EDGES"),
                                    ("loose_vertices", "warning", "LOOSE_VERTICES"),
                                    ("degenerate_faces", "warning", "DEGENERATE_FACES"),
                                    ("ngons", "info", "NGONS")):
            if mesh.get(key):
                add(severity, code, name, f"{mesh[key]} found")
        if mesh.get("uv_layers") == 0:
            add("warning", "NO_UV", name, "No UV layer")
        if mesh.get("unapplied_scale"):
            add("warning", "UNAPPLIED_SCALE", name, "Object scale is not 1,1,1")
        if mesh.get("material_slots", 0) > max_material_slots:
            add("info", "MATERIAL_SLOTS", name, f"{mesh['material_slots']} slots")
    return {"findings": findings, "recommendations": recommend(findings), "errors": []}


def recommend(findings):
    codes = sorted({f["code"] for f in findings if f.get("code") in ADVICE})
    return [{"code": code, "advice": ADVICE[code]} for code in codes]


def analyze_file(path, max_shadow_lights=4, max_material_slots=4):
    text = Path(path).read_text(encoding="utf-8-sig", errors="strict")
    # Accept raw editor or Blender logs that contain the report markers.
    if "NB_REPORT_BEGIN" in text:
        text = text.split("NB_REPORT_BEGIN", 1)[1].split("NB_REPORT_END", 1)[0]
    return analyze(json.loads(text), max_shadow_lights, max_material_slots)
