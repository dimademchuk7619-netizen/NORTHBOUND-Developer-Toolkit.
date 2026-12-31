"""Explicit-directory plugin loader with a small validated API."""
import importlib.util
from pathlib import Path


PLUGIN_API = "northbound-plugin-v1"


def _validate(module, path):
    if getattr(module, "PLUGIN_API", None) != PLUGIN_API:
        raise ValueError(f"Plugin has no {PLUGIN_API} API: {path}")
    if not callable(getattr(module, "analyze", None)):
        raise ValueError(f"Plugin has no analyze() function: {path}")
    if not isinstance(getattr(module, "NAME", None), str):
        raise ValueError(f"Plugin has no NAME: {path}")


def load_plugins(directory):
    """Load .py plugins from an explicit directory. Plugins are trusted code."""
    directory = Path(directory).resolve()
    if not directory.is_dir():
        raise ValueError("Plugin directory does not exist")
    plugins = []
    for path in sorted(directory.glob("*.py")):
        spec = importlib.util.spec_from_file_location("northbound_plugin_" + path.stem, path)
        if spec is None or spec.loader is None:
            raise ValueError(f"Cannot load plugin: {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _validate(module, path)
        plugins.append({"name": module.NAME, "path": str(path), "module": module})
    return plugins


def discover_plugins(directory):
    """List plugin filenames without executing plugin code."""
    directory = Path(directory).resolve()
    if not directory.is_dir():
        raise ValueError("Plugin directory does not exist")
    return [{"name": path.stem, "path": str(path)} for path in sorted(directory.glob("*.py"))]


def run_plugins(directory, report, confirm=False):
    if not confirm:
        raise ValueError("Third-party plugin execution requires confirm=True")
    results = []
    for plugin in load_plugins(directory):
        result = plugin["module"].analyze(report)
        if not isinstance(result, dict):
            raise ValueError(f"Plugin result must be a dict: {plugin['name']}")
        results.append({"plugin": plugin["name"], "result": result})
    return {"plugin_api": PLUGIN_API, "results": results}
