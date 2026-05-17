from __future__ import annotations

import os
from dataclasses import dataclass

from fastapi import Header, HTTPException


@dataclass
class AuthContext:
    api_key: str
    role: str


def _allowed_keys() -> dict[str, str]:
    # format: "key1:admin,key2:ops"
    raw = os.getenv("CARDIOAUTH_API_KEYS", "dev-secret-key:admin")
    out: dict[str, str] = {}
    for pair in raw.split(","):
        pair = pair.strip()
        if not pair or ":" not in pair:
            continue
        k, role = pair.split(":", 1)
        out[k.strip()] = role.strip()
    return out


def require_api_key(x_api_key: str | None = Header(default=None)) -> AuthContext:
    keys = _allowed_keys()
    role = keys.get(x_api_key or "")
    if not role:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return AuthContext(api_key=x_api_key or "", role=role)


def require_role(context: AuthContext, allowed: set[str]) -> None:
    if context.role not in allowed:
        raise HTTPException(status_code=403, detail="Forbidden")
