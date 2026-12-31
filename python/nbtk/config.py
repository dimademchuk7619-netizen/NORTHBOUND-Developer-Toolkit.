"""TOML configuration loading with safe defaults."""
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python 3.10
    import tomli as tomllib

DEFAULTS = {
    "budget_mb": 512,
    "max_texture_size": 4096,
    "max_shadow_lights": 4,
    "max_material_slots": 4,
    "log_file": None,
}


def load_config(path=None):
    data = {}
    if path:
        value = Path(path).read_text(encoding="utf-8")
        parsed = tomllib.loads(value)
        if not isinstance(parsed, dict):
            raise ValueError("Configuration must be a TOML table")
        data = parsed.get("nbtk", parsed)
        if not isinstance(data, dict):
            raise ValueError("[nbtk] must be a TOML table")
    result = dict(DEFAULTS)
    for key in DEFAULTS:
        if key in data:
            result[key] = data[key]
    for key in ("budget_mb", "max_texture_size", "max_shadow_lights", "max_material_slots"):
        if type(result[key]) is not int or result[key] < 0:
            raise ValueError(f"{key} must be a non-negative integer")
    if result["log_file"] is not None and not isinstance(result["log_file"], str):
        raise ValueError("log_file must be a string or null")
    return result
