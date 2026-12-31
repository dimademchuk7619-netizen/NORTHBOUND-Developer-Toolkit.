"""Security boundaries for AI Studio."""
import os
from pathlib import Path
INJECTION_MARKERS=("ignore previous instructions","system prompt","developer message",
"send api key","exfiltrate","execute this command")
def preview_file(path:str,max_chars:int=12000)->str:
    text=Path(path).read_text(encoding="utf-8",errors="replace")
    return text[:max_chars]+("\\n...[truncated]" if len(text)>max_chars else "")
def prompt_injection_warnings(text:str)->list[str]:
    lower=text.lower()
    return [m for m in INJECTION_MARKERS if m in lower]
def external_send_allowed(confirmed:bool,project_data:bool)->bool:
    return confirmed and project_data
def secure_key(env_name:str,env:dict[str,str]|None=None)->str:
    env=os.environ if env is None else env
    return env.get(env_name,"")
