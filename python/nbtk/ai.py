"""Official-documentation multi-provider AI adapter."""
from __future__ import annotations

import builtins
import json
import os
import threading
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Iterator


class AIError(Exception): pass
class AuthenticationError(AIError): pass
class RateLimitError(AIError): pass
class TimeoutError(AIError): pass
class CancelledError(AIError): pass
class ModelListUnsupported(AIError): pass


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    api_key_env: str
    models_url: str
    protocol: str


PROVIDERS = {
 "openai": Provider("OpenAI GPT","https://api.openai.com/v1","OPENAI_API_KEY","/models","openai"),
 "anthropic": Provider("Anthropic Claude","https://api.anthropic.com/v1","ANTHROPIC_API_KEY","/models","anthropic"),
 "gemini": Provider("Google Gemini","https://generativelanguage.googleapis.com/v1beta","GOOGLE_API_KEY","/models","gemini"),
 "deepseek": Provider("DeepSeek","https://api.deepseek.com","DEEPSEEK_API_KEY","/models","openai"),
 "qwen": Provider("Qwen","https://dashscope-intl.aliyuncs.com/compatible-mode/v1","DASHSCOPE_API_KEY","","openai"),
 "openrouter": Provider("OpenRouter","https://openrouter.ai/api/v1","OPENROUTER_API_KEY","/models","openai"),
 "ollama": Provider("Ollama","http://localhost:11434","OLLAMA_API_KEY","/api/tags","ollama"),
 "openai-compatible": Provider("OpenAI-compatible","","OPENAI_COMPATIBLE_API_KEY","/models","openai"),
}
LAST_USAGE: dict[str,int] = {}


def provider_names() -> list[str]: return list(PROVIDERS)


def api_key(provider: str, env: dict[str,str] | None = None) -> str:
    env = os.environ if env is None else env
    spec = PROVIDERS.get(provider)
    if spec is None: raise AIError(f"Unknown provider: {provider}")
    key = env.get(spec.api_key_env, "").strip()
    if provider not in ("ollama","openai-compatible") and not key:
        raise AuthenticationError(f"Missing {spec.api_key_env}")
    return key


def _http_error(exc: urllib.error.HTTPError) -> AIError:
    body = exc.read().decode("utf-8","replace")
    if exc.code in (401,403): return AuthenticationError(body or f"HTTP {exc.code}")
    if exc.code == 429: return RateLimitError(body or "Rate limit exceeded")
    return AIError(f"HTTP {exc.code}: {body}")


def _request(url: str, payload: dict[str,Any] | None, headers: dict[str,str],
             timeout: float, cancel: threading.Event | None = None) -> bytes:
    if cancel and cancel.is_set(): raise CancelledError("Generation cancelled")
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url,data=data,headers=headers,
                                 method="GET" if payload is None else "POST")
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response: return response.read()
    except urllib.error.HTTPError as exc: raise _http_error(exc) from exc
    except urllib.error.URLError as exc:
        reason = exc.reason
        if isinstance(reason,builtins.TimeoutError):
            raise TimeoutError("Request timed out") from exc
        raise AIError(str(reason)) from exc
    except TimeoutError as exc: raise TimeoutError("Request timed out") from exc


def list_models(provider: str, base_url: str="", api_key_value: str="",
                timeout: float=20.0, env: dict[str,str]|None=None) -> list[str]:
    spec=PROVIDERS[provider]
    if not spec.models_url: raise ModelListUnsupported(
        "Qwen compatible-mode official docs do not expose a model-list API; enter model ID manually")
    base=(base_url or spec.base_url).rstrip("/")
    if not base: raise AIError("base_url is required for openai-compatible")
    key=api_key_value or api_key(provider,env)
    headers={"Accept":"application/json"}
    url=base+spec.models_url
    if provider=="anthropic":
        headers.update({"x-api-key":key,"anthropic-version":"2026-10-21"})
    elif provider=="gemini":
        url+="?key="+urllib.parse.quote(key)
    else:
        if key: headers["Authorization"]="Bearer "+key
    data=json.loads(_request(url,None,headers,timeout))
    if provider=="ollama": return [m["name"] for m in data.get("models",[])]
    if provider=="gemini": return [m["name"].split("/")[-1] for m in data.get("models",[])]
    return [m["id"] for m in data.get("data",[])]


def _payload(provider: str, model: str, messages: list[dict[str,str]],
             stream: bool, temperature: float) -> tuple[str,dict[str,Any]]:
    if provider=="ollama":
        return "/api/chat",{"model":model,"messages":messages,"stream":stream,
                            "options":{"temperature":temperature}}
    if provider=="anthropic":
        system=next((m["content"] for m in messages if m["role"]=="system"), "")
        return "/messages",{"model":model,"system":system,"messages":[m for m in messages if m["role"]!="system"],
                             "stream":stream,"max_tokens":4096,"temperature":temperature}
    if provider=="gemini":
        suffix="streamGenerateContent" if stream else "generateContent"
        system="\n\n".join(m["content"] for m in messages if m["role"]=="system")
        contents=[{"role":"user" if m["role"]!="assistant" else "model",
                   "parts":[{"text":m["content"]}]} for m in messages if m["role"]!="system"]
        payload={"contents":contents,"generationConfig":{"temperature":temperature}}
        if system:
            payload["systemInstruction"]={"parts":[{"text":system}]}
        return f"/models/{urllib.parse.quote(model,safe='')}:{suffix}",payload
    return "/chat/completions",{"model":model,"messages":messages,"stream":stream,
                                 "temperature":temperature}


def chat(provider: str, model: str, messages: list[dict[str,str]], stream: bool=False,
         timeout: float=60.0, base_url: str="", api_key_value: str="",
         temperature: float=.2,cancel: threading.Event|None=None,
         env: dict[str,str]|None=None,on_delta:Callable[[str],None]|None=None) -> str:
    spec=PROVIDERS[provider]; base=(base_url or spec.base_url).rstrip("/")
    key=api_key_value or api_key(provider,env)
    path,payload=_payload(provider,model,messages,stream,temperature)
    url=base+path
    headers={"Content-Type":"application/json"}
    if provider=="anthropic":
        headers.update({"x-api-key":key,"anthropic-version":"2026-10-21"})
    elif provider=="gemini":
        url+=("&" if "?" in url else "?")+"key="+urllib.parse.quote(key)
        if stream: url+="&alt=sse"
    elif provider=="ollama" and key:
        headers["Authorization"]="Bearer "+key
    elif provider!="ollama" and key:
        headers["Authorization"]="Bearer "+key
    if stream:
        LAST_USAGE.clear()
        result="".join(_stream(provider,url,payload,headers,timeout,cancel,on_delta))
        return result
    raw=_request(url,payload,headers,timeout,cancel); data=json.loads(raw)
    LAST_USAGE.clear()
    if provider=="ollama":
        LAST_USAGE.update({"input_tokens":data.get("prompt_eval_count",0),
                           "output_tokens":data.get("eval_count",0)})
        return data.get("message",{}).get("content","")
    if provider=="anthropic":
        usage=data.get("usage",{})
        LAST_USAGE.update({"input_tokens":usage.get("input_tokens",0),
                           "output_tokens":usage.get("output_tokens",0)})
        return "".join(b.get("text","") for b in data.get("content",[]))
    if provider=="gemini":
        usage=data.get("usageMetadata",{})
        LAST_USAGE.update({"input_tokens":usage.get("promptTokenCount",0),
                           "output_tokens":usage.get("candidatesTokenCount",0)})
        return "".join(p.get("text","") for p in data.get("candidates",[{}])[0].get("content",{}).get("parts",[]))
    usage=data.get("usage",{})
    LAST_USAGE.update({"input_tokens":usage.get("prompt_tokens",0),
                       "output_tokens":usage.get("completion_tokens",0)})
    return data["choices"][0]["message"]["content"]


def _stream(provider: str,url:str,payload:dict[str,Any],headers:dict[str,str],
            timeout:float,cancel:threading.Event|None,
            on_delta:Callable[[str],None]|None) -> Iterator[str]:
    req=urllib.request.Request(url,data=json.dumps(payload).encode("utf-8"),
                               headers=headers,method="POST")
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response:
            for raw in response:
                if cancel and cancel.is_set(): raise CancelledError("Generation cancelled")
                line=raw.decode("utf-8","replace").strip()
                if provider=="ollama":
                    obj=json.loads(line); delta=obj.get("message",{}).get("content","")
                    LAST_USAGE.update({"input_tokens":obj.get("prompt_eval_count",0),
                                       "output_tokens":obj.get("eval_count",0)})
                else:
                    if not line.startswith("data:"): continue
                    data=line[5:].strip()
                    if data=="[DONE]": break
                    obj=json.loads(data); delta=""
                    if provider=="anthropic":
                        if obj.get("type")=="content_block_delta":
                            delta=obj.get("delta",{}).get("text","")
                        elif obj.get("type")=="message_start":
                            LAST_USAGE["input_tokens"]=obj.get("message",{}).get("usage",{}).get("input_tokens",0)
                        elif obj.get("type")=="message_delta":
                            LAST_USAGE["output_tokens"]=obj.get("usage",{}).get("output_tokens",0)
                    elif provider=="gemini":
                        delta=obj.get("candidates",[{}])[0].get("content",{}).get("parts",[{}])[0].get("text","")
                        usage=obj.get("usageMetadata",{})
                        LAST_USAGE.update({"input_tokens":usage.get("promptTokenCount",0),
                                           "output_tokens":usage.get("candidatesTokenCount",0)})
                    else:
                        delta=obj.get("choices",[{}])[0].get("delta",{}).get("content","")
                        usage=obj.get("usage",{})
                        if usage:
                            LAST_USAGE.update({"input_tokens":usage.get("prompt_tokens",0),
                                               "output_tokens":usage.get("completion_tokens",0)})
                if delta:
                    if on_delta: on_delta(delta)
                    yield delta
    except urllib.error.HTTPError as exc: raise _http_error(exc) from exc
    except urllib.error.URLError as exc:
        reason=exc.reason
        if isinstance(reason,builtins.TimeoutError): raise TimeoutError("Request timed out") from exc
        raise AIError(str(reason)) from exc


def estimate_cost(input_tokens:int,output_tokens:int,input_rate:float=0,
                  output_rate:float=0) -> float:
    """Explicit USD per million token rates; no invented prices."""
    return input_tokens/1_000_000*input_rate+output_tokens/1_000_000*output_rate
