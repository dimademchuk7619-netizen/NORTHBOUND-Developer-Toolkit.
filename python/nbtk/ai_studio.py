"""AI Studio controller for chat history, context, preview and usage."""
from __future__ import annotations

import difflib
import threading
from pathlib import Path
from typing import Any

from .ai import chat, estimate_cost, LAST_USAGE
from .ai_security import preview_file, prompt_injection_warnings


class AIStudio:
    def __init__(self):
        self.history: list[dict[str,str]] = []
        self.cancel = threading.Event()
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.cost = 0.0

    def send(self, provider: str, model: str, text: str, stream: bool=True,
             base_url: str="", api_key_value: str="", on_delta=None,
             input_rate: float=0, output_rate: float=0) -> str:
        self.history.append({"role":"user","content":text})
        LAST_USAGE.clear()
        response=chat(provider,model,self.history,stream=stream,base_url=base_url,
                      api_key_value=api_key_value,cancel=self.cancel,on_delta=on_delta)
        self.history.append({"role":"assistant","content":response})
        input_tokens=LAST_USAGE.get("input_tokens",len(text.split()))
        output_tokens=LAST_USAGE.get("output_tokens",len(response.split()))
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.cost += estimate_cost(input_tokens,output_tokens,input_rate,output_rate)
        return response

    def add_context(self, text: str) -> None:
        self.history.append({"role":"system","content":text})

    def analyze_file(self, path: str, max_chars: int=12000) -> dict[str,Any]:
        text=preview_file(path,max_chars)
        return {"path":path,"preview":text,"warnings":prompt_injection_warnings(text)}

    def diff(self, before: str, after: str) -> str:
        return "".join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),
                                            fromfile="before",tofile="after"))

    def usage(self) -> dict[str,Any]:
        return {"input_tokens":self.total_input_tokens,"output_tokens":self.total_output_tokens,
                "cost_usd":self.cost}
