"""User-confirmed multi-provider collaboration."""
from typing import Callable

from .ai import chat


def collaborate(task: str, providers: list[tuple[str,str]], confirmed: bool,
                on_response: Callable[[str,str],None]|None=None,
                call: Callable[...,str]=chat) -> list[dict[str,str]]:
    if not confirmed: raise PermissionError("User confirmation required")
    results=[]
    for provider,model in providers:
        response=call(provider,model,[{"role":"user","content":task}],stream=False)
        results.append({"provider":provider,"model":model,"response":response})
        if on_response: on_response(provider,response)
    return results
