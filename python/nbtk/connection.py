"""Environment and optional OS secure-storage API key access."""
from __future__ import annotations

import os
from typing import Any


def get_key(env_name: str, env: dict[str,str]|None=None) -> str:
    env=os.environ if env is None else env
    return env.get(env_name,"").strip()


def save_key(service: str, account: str, value: str) -> bool:
    try:
        import keyring
        keyring.set_password(service,account,value)
        return True
    except ImportError:
        return False


def load_key(service: str, account: str) -> str:
    try:
        import keyring
        return keyring.get_password(service,account) or ""
    except ImportError:
        return ""
