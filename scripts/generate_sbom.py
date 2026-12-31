"""Generate a CycloneDX 1.5 JSON SBOM for current runtime/build dependencies."""
import json
from datetime import datetime, timezone


components = [
    {"type": "library", "bom-ref": "northbound-toolkit", "name": "northbound-toolkit",
     "version": "1.0.0rc5", "licenses": [{"license": {"id": "MIT"}}]},
    {"type": "library", "bom-ref": "tomli", "name": "tomli", "version": ">=2",
     "licenses": [{"license": {"id": "MIT"}}], "scope": "required"},
    {"type": "library", "bom-ref": "setuptools", "name": "setuptools", "version": ">=77",
     "licenses": [{"license": {"id": "MIT"}}], "scope": "optional"},
]

sbom = {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
        "metadata": {"timestamp": datetime.now(timezone.utc).isoformat(),
                     "component": {"type": "application", "name": "NORTHBOUND Developer Toolkit",
                                   "version": "1.0.0rc5"}},
        "components": components}
print(json.dumps(sbom, indent=2))
