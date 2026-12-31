# Plugin System

The plugin system loads reviewed Python modules from an explicit directory.
Plugins are trusted code and are not sandboxed.

## Contract

```python
PLUGIN_API = "northbound-plugin-v1"
NAME = "My Analyzer"

def analyze(report):
    return {"findings": []}
```

`analyze(report)` receives a dict and must return a dict.

## CLI

```sh
nbtk plugins /explicit/plugin/directory
nbtk plugins /explicit/plugin/directory --run --report report.json
```

## Security

- Load only reviewed plugins.
- Do not load plugins from untrusted downloads.
- Plugins can access the same filesystem/process permissions as NORTHBOUND.
- Plugins are not sandboxed.
- Plugin failures are surfaced; no broad success-shaped fallback.
