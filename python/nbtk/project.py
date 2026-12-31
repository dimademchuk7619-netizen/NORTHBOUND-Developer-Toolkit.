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
    findings, errors = [], []
    modules = set()
    for path in iter_files(root, errors=errors):
        if path.name.endswith(".Build.cs"):
            modules.add(path.name[:-9])
        try:
            size = path.stat().st_size
            if size > LIMITS["file_bytes"]:
                findings.append(finding("info", "FILE_LARGE", str(path.relative_to(root)), str(size)))
        except OSError as exc:
            errors.append(str(exc))
    for module in data.get("Modules", []):
        if module["Name"] not in modules:
            findings.append(finding("warning", "MODULE_NO_BUILD_FILE", module["Name"], "Missing Build.cs"))
    if not (root / "Config" / "DefaultEngine.ini").is_file():
        findings.append(finding("info", "NO_DEFAULT_ENGINE_INI", "Config", "file not found"))
    return dict(findings=findings, summary=summarize(findings), errors=errors)
