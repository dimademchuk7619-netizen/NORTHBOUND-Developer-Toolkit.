"""Read-only Unreal project audit."""
import json
from pathlib import Path
from .rules import LIMITS, finding, summarize
from .scan import iter_files


def audit_project(root):
    root = Path(root)
    descriptors = sorted(root.glob("*.uproject"))
    if len(descriptors) != 1:
        raise ValueError("Expected exactly one .uproject")
    data = json.loads(descriptors[0].read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("The .uproject must contain a JSON object")
    module_list, plugins = data.get("Modules", []), data.get("Plugins", [])
    for items in (module_list, plugins):
        if not isinstance(items, list) or not all(isinstance(i, dict) and isinstance(i.get("Name"), str) for i in items):
            raise ValueError("Modules and Plugins must be lists of objects with a Name")
    findings, errors = [], []
    engine = data.get("EngineAssociation")
    if engine and engine != "5.8":
        findings.append(finding("info", "ENGINE_VERSION", descriptors[0].name, str(engine)))
    names = [p["Name"] for p in plugins]
    for name in sorted({n for n in names if names.count(n) > 1}):
        findings.append(finding("warning", "DUPLICATE_PLUGIN", name, "Listed more than once"))
    has_content, has_map = False, False
    modules = set()
    for path in iter_files(root, errors=errors):
        if path.name.endswith(".Build.cs"):
            modules.add(path.name[:-9])
        if path.relative_to(root).parts[0] == "Content":
            has_content = True
            has_map = has_map or path.suffix.lower() == ".umap"
        try:
            size = path.stat().st_size
            if size > LIMITS["file_bytes"]:
                findings.append(finding("info", "FILE_LARGE", str(path.relative_to(root)), str(size)))
        except OSError as exc:
            errors.append(str(exc))
    for module in module_list:
        if module["Name"] not in modules:
            findings.append(finding("warning", "MODULE_NO_BUILD_FILE", module["Name"], "Missing Build.cs"))
    if has_content and not has_map:
        findings.append(finding("info", "NO_MAPS", "Content", "No .umap files"))
    if not (root / "Config" / "DefaultEngine.ini").is_file():
        findings.append(finding("info", "NO_DEFAULT_ENGINE_INI", "Config", "file not found"))
    return dict(findings=findings, summary=summarize(findings), errors=errors)
