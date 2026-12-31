"""Connect real NORTHBOUND reports to AI context previews."""
from pathlib import Path
from typing import Any
from .advanced import analyze_assets
from .benchmark import benchmark
from .health import health
def project_context(project:str,profile:str="MEDIUM")->dict[str,Any]:
    path=Path(project)
    if not path.is_dir(): raise ValueError("Project folder does not exist")
    return {"project":str(path),"assets":analyze_assets(path,profile,workers=0),
            "health":health(path),"benchmark":benchmark(path,repeats=1,workers=0)}
def preview_payload(context:dict[str,Any],max_chars:int=12000)->str:
    import json
    text=json.dumps(context,indent=2,ensure_ascii=True)
    return text if len(text)<=max_chars else text[:max_chars]+"\\n...[preview truncated]"
