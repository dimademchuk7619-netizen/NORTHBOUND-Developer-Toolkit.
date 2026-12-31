"""Advanced, read-only project analysis with explicit heuristic/measurement labels."""
import hashlib
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

from .integrity import sha256_file
from .parallel import scan_parallel
from .scan import iter_files
from .textures import estimate_bytes, image_size

PROFILES = {
    "LOW": {"texture_budget_mb": 256, "max_texture": 2048, "polygon_budget": 500000,
            "vram_budget_mb": 512, "max_material_slots": 8, "max_shadow_lights": 2},
    "MEDIUM": {"texture_budget_mb": 512, "max_texture": 4096, "polygon_budget": 1000000,
               "vram_budget_mb": 1024, "max_material_slots": 6, "max_shadow_lights": 4},
    "HIGH": {"texture_budget_mb": 1024, "max_texture": 4096, "polygon_budget": 2500000,
             "vram_budget_mb": 2048, "max_material_slots": 4, "max_shadow_lights": 6},
    "ULTRA": {"texture_budget_mb": 2048, "max_texture": 8192, "polygon_budget": 5000000,
              "vram_budget_mb": 4096, "max_material_slots": 3, "max_shadow_lights": 8},
    "AAA": {"texture_budget_mb": 4096, "max_texture": 8192, "polygon_budget": 10000000,
            "vram_budget_mb": 8192, "max_material_slots": 2, "max_shadow_lights": 10},
}

TEXTURE_SUFFIXES = {".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".exr"}
MODEL_SUFFIXES = {".fbx", ".obj", ".gltf", ".glb", ".blend"}
MATERIAL_SUFFIXES = {".mat", ".material", ".mtl", ".uasset"}
DEPENDENCY_SUFFIXES = {".json", ".toml", ".ini", ".cfg", ".uproject", ".uasset", ".umap",
                       ".mtl", ".material", ".mat", ".blend", ".fbx", ".obj"}


def _category(path):
    suffix = path.suffix.lower()
    if suffix in {".uasset", ".umap", ".uproject"}:
        return "unreal"
    if suffix in TEXTURE_SUFFIXES:
        return "texture"
    if suffix in MODEL_SUFFIXES:
        return "geometry"
    if suffix in MATERIAL_SUFFIXES:
        return "material"
    if suffix in {".wav", ".mp3", ".ogg", ".flac"}:
        return "audio"
    return "other"


def _safe_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None


def _dependency_refs(text):
    refs = set()
    for token in text.replace("\\", "/").replace('"', " ").replace("'", " ").split():
        token = token.strip(" ,;:{}[]()")
        if "/" in token and "." in token.rsplit("/", 1)[-1]:
            refs.add(token)
    return refs


def analyze_assets(root, profile="MEDIUM", workers=0, cache=None, max_files=0,
                  memory_limit_mb=0, cancel_event=None):
    """Analyze project files. Estimates are explicitly marked heuristic."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    profile = profile.upper()
    if profile not in PROFILES:
        raise ValueError("Unknown optimization profile")
    state = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            try:
                stat = path.stat()
                state.update(str(path.relative_to(root)).encode())
                state.update(str(stat.st_size).encode())
                state.update(str(stat.st_mtime_ns).encode())
            except OSError:
                continue
    key = f"advanced:{root}:{profile}:{workers}:{max_files}:{memory_limit_mb}:{state.hexdigest()}"
    if cache:
        cached = cache.get(key)
        if cached is not None:
            return cached
    entries = scan_parallel(root, workers=workers, max_files=max_files,
                            memory_limit_mb=memory_limit_mb, cancel_event=cancel_event)
    assets = []
    categories = Counter()
    bytes_by_category = Counter()
    extensions = Counter()
    texture_vram = 0
    texture_count = 0
    dependency_refs = defaultdict(set)
    dependency_files = {}
    for entry in entries:
        if entry.get("error") or entry["path"] == "ERROR":
            continue
        path = Path(entry["path"])
        rel = path.relative_to(root).as_posix()
        category = _category(path)
        categories[category] += 1
        bytes_by_category[category] += entry["size"]
        extensions[path.suffix.lower() or "(none)"] += 1
        item = {"path": rel, "bytes": entry["size"], "category": category,
                "sha256": entry["sha256"], "kind": "heuristic"}
        if category == "texture":
            texture_count += 1
            try:
                width, height = image_size(path)
                estimate = estimate_bytes(width, height)
                texture_vram += estimate
                item.update({"width": width, "height": height,
                             "estimated_vram_bytes": estimate,
                             "measurement": "heuristic"})
            except (OSError, ValueError):
                item["measurement"] = "unreadable"
        assets.append(item)
        if path.suffix.lower() in DEPENDENCY_SUFFIXES:
            try:
                text = path.read_text(encoding="utf-8-sig", errors="strict")
            except (OSError, UnicodeError):
                continue
            refs = _dependency_refs(text)
            dependency_refs[rel].update(refs)
            dependency_files[rel] = refs
    all_paths = {a["path"].replace("\\", "/") for a in assets}
    dependencies = []
    used = set()
    for source, refs in sorted(dependency_refs.items()):
        targets = []
        for ref in sorted(refs):
            match = next((p for p in all_paths if p.endswith(ref.lstrip("./"))), None)
            if match:
                targets.append(match)
                used.add(match)
        dependencies.append({"source": source, "targets": targets,
                             "unresolved": sorted(refs - {t for t in targets})})
    unused = sorted(p for p in all_paths if p not in used and _category(Path(p)) in
                    {"texture", "geometry", "material", "audio"})
    profile_values = PROFILES[profile]
    findings = []
    if texture_vram > profile_values["vram_budget_mb"] * 1024 * 1024:
        findings.append({"severity": "warning", "code": "VRAM_BUDGET",
                         "subject": "textures", "message": "Estimated VRAM exceeds profile budget",
                         "measurement": "heuristic"})
    if texture_count and profile_values["max_texture"] > 0:
        oversized = [a["path"] for a in assets if a.get("width", 0) > profile_values["max_texture"]
                     or a.get("height", 0) > profile_values["max_texture"]]
        if oversized:
            findings.append({"severity": "warning", "code": "TEXTURE_PROFILE",
                             "subject": "textures", "message": f"{len(oversized)} textures exceed profile size",
                             "measurement": "heuristic"})
    result = {
        "schema": "northbound-advanced-v1",
        "root": str(root),
        "profile": profile,
        "measurement_policy": "heuristic estimates are not engine measurements",
        "asset_count": len(assets),
        "categories": dict(sorted(categories.items())),
        "bytes_by_category": dict(sorted(bytes_by_category.items())),
        "extensions": dict(sorted(extensions.items())),
        "assets": assets,
        "texture_count": texture_count,
        "estimated_vram_bytes": texture_vram,
        "estimated_vram_mb": round(texture_vram / (1024 * 1024), 3),
        "dependencies": dependencies,
        "potentially_unused": unused,
        "unused_policy": "heuristic candidates; never deleted",
        "findings": findings,
        "optimization_profile": profile_values,
        "errors": [],
    }
    if cache:
        cache.set(key, result)
    return result


def analyze_geometry(report, polygon_budget=1000000):
    """Analyze a JSON editor report; geometry values are report measurements."""
    if not isinstance(report, dict):
        raise ValueError("Geometry report must be a JSON object")
    meshes = report.get("geometry", [])
    if not isinstance(meshes, list):
        raise ValueError("geometry must be a list")
    total = 0
    details = []
    for mesh in meshes:
        if not isinstance(mesh, dict):
            raise ValueError("geometry entries must be objects")
        polygons = mesh.get("polygons", mesh.get("triangle_count", 0))
        if type(polygons) is not int or polygons < 0:
            raise ValueError("polygon count must be a non-negative integer")
        total += polygons
        details.append({"name": mesh.get("name", "?"), "polygons": polygons,
                        "non_manifold_edges": mesh.get("non_manifold_edges", 0),
                        "open_edges": mesh.get("open_edges", 0),
                        "uv_layers": mesh.get("uv_layers", 0)})
    findings = []
    if total > polygon_budget:
        findings.append({"severity": "warning", "code": "POLYGON_BUDGET",
                         "subject": "geometry", "message": f"{total} polygons exceed budget",
                         "measurement": "editor report"})
    return {"polygon_count": total, "polygon_budget": polygon_budget,
            "meshes": details, "findings": findings,
            "measurement_policy": "polygon values come from editor report"}


def analyze_materials(report):
    if not isinstance(report, dict):
        raise ValueError("Material report must be a JSON object")
    details = report.get("materials_detail", {})
    if not isinstance(details, dict):
        raise ValueError("materials_detail must be an object")
    findings = []
    for name, info in sorted(details.items()):
        if not isinstance(info, dict):
            continue
        slots = info.get("slots", 0)
        if type(slots) is int and slots > 4:
            findings.append({"severity": "info", "code": "MATERIAL_SLOTS", "subject": name,
                             "message": f"{slots} slots", "measurement": "editor report"})
        if "TRANSLUCENT" in str(info.get("blend_mode", "")).upper():
            findings.append({"severity": "info", "code": "MATERIAL_TRANSLUCENT", "subject": name,
                             "message": "translucent material", "measurement": "editor report"})
    return {"material_count": len(details), "findings": findings,
            "measurement_policy": "material values come from editor report"}


def analyze_lighting(report, max_shadow_lights=4):
    if not isinstance(report, dict):
        raise ValueError("Lighting report must be a JSON object")
    lights = report.get("lights", [])
    if not isinstance(lights, list):
        raise ValueError("lights must be a list")
    shadowed = sum(1 for light in lights if isinstance(light, dict) and light.get("cast_shadows"))
    movable = sum(1 for light in lights if isinstance(light, dict)
                  and "MOVABLE" in str(light.get("mobility", "")).upper())
    findings = []
    if shadowed > max_shadow_lights:
        findings.append({"severity": "warning", "code": "SHADOW_LIGHTS", "subject": "level",
                         "message": f"{shadowed} shadow-casting lights",
                         "measurement": "editor report"})
    if movable > max_shadow_lights:
        findings.append({"severity": "info", "code": "MOVABLE_LIGHTS", "subject": "level",
                         "message": f"{movable} movable lights", "measurement": "editor report"})
    return {"light_count": len(lights), "shadow_casting": shadowed, "movable": movable,
            "findings": findings, "measurement_policy": "light values come from editor report"}


def extended_compare(before, after):
    """Extended BEFORE/AFTER report with explicit added/removed/changed categories."""
    if not isinstance(before, dict) or not isinstance(after, dict):
        raise ValueError("Reports must be JSON objects")
    changes = []
    added = []
    removed = []

    def walk(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(a.keys() - b.keys()):
                removed.append({"path": path + [key], "before": a[key]})
            for key in sorted(b.keys() - a.keys()):
                added.append({"path": path + [key], "after": b[key]})
            for key in sorted(a.keys() & b.keys()):
                walk(a[key], b[key], path + [key])
        elif isinstance(a, list) and isinstance(b, list):
            for index in range(len(b), len(a)):
                removed.append({"path": path + [index], "before": a[index]})
            for index in range(len(a), len(b)):
                added.append({"path": path + [index], "after": b[index]})
            for index, (x, y) in enumerate(zip(a, b)):
                walk(x, y, path + [index])
        elif type(a) in (int, float) and type(b) in (int, float) and a != b:
            changes.append({"path": path, "before": a, "after": b, "delta": b - a})
        elif a != b:
            changes.append({"path": path, "before": a, "after": b})
    walk(before, after, [])
    return {"schema": "northbound-diff-v1", "changes": changes, "added": added,
            "removed": removed, "summary": {"changed": len(changes), "added": len(added),
                                             "removed": len(removed)}}
