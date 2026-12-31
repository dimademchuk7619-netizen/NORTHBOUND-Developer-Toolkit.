"""Controlled large-project structure analysis."""
import os
from pathlib import Path
from typing import Any

SKIP={".git",".svn",".hg","node_modules","__pycache__",".northbound"}


def project_structure(project:str,max_files:int=5000,max_depth:int=8)->dict[str,Any]:
    root=Path(project)
    if not root.is_dir(): raise ValueError("Project folder does not exist")
    files=[]; dirs=[]; truncated=False
    for base,dirs_in,files_in in os.walk(root):
        dirs_in[:] = [d for d in dirs_in if d not in SKIP]
        rel=Path(base).relative_to(root)
        if len(rel.parts)>=max_depth: dirs_in[:]=[]
        dirs.append(rel.as_posix() or ".")
        for name in sorted(files_in):
            files.append((rel/name).as_posix())
            if len(files)>=max_files:
                truncated=True; break
        if truncated: break
    return {"root":str(root),"directories":dirs,"files":files,"truncated":truncated,
            "limits":{"max_files":max_files,"max_depth":max_depth}}
