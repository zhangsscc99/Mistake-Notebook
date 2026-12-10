"""Small types that do not import the retrieval stack."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class HttpSettings:
    host: str = "127.0.0.1"
    port: int = 8091
    token: str = "local-dev"


def collection_for(user_id: str) -> str:
    if not str(user_id).isdigit():
        raise ValueError("user_id 必须是数字")
    return f"mistakes-{user_id}"
