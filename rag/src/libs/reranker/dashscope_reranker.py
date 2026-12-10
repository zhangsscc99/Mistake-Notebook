"""DashScope text-rerank model. Query and document are scored together."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Dict, List, Optional

from src.libs.reranker.base_reranker import BaseReranker

ENDPOINT = "https://dashscope.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank"


class DashScopeRerankError(RuntimeError):
    """Raised when the DashScope rerank API fails."""


class DashScopeReranker(BaseReranker):
    """Call Aliyun's dedicated rerank model, not a chat model."""

    def __init__(self, settings: Any, **kwargs: Any) -> None:
        self.model = getattr(settings.rerank, "model", None) or "gte-rerank-v2"
        self.api_key = (
            os.environ.get("DASHSCOPE_API_KEY")
            or os.environ.get("AI_ALIYUN_API_KEY")
            or getattr(settings.llm, "api_key", None)
        )
        if not self.api_key:
            raise DashScopeRerankError("缺少 DASHSCOPE_API_KEY")
        self.endpoint = os.environ.get("DASHSCOPE_RERANK_URL", ENDPOINT)

    def rerank(
        self,
        query: str,
        candidates: List[Dict[str, Any]],
        trace: Optional[Any] = None,
        **kwargs: Any,
    ) -> List[Dict[str, Any]]:
        self.validate_query(query)
        self.validate_candidates(candidates)
        documents = [(candidate.get("text") or "")[:4000] for candidate in candidates]
        payload = {
            "model": self.model,
            "input": {"query": query, "documents": documents},
            "parameters": {"return_documents": False, "top_n": len(documents)},
        }
        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                body = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:400] if hasattr(exc, "read") else str(exc)
            raise DashScopeRerankError(detail) from exc

        ranked = (body.get("output") or {}).get("results") or []
        if not ranked:
            raise DashScopeRerankError(f"排序结果为空: {json.dumps(body, ensure_ascii=False)[:300]}")

        ordered: List[Dict[str, Any]] = []
        for item in ranked:
            index = int(item["index"])
            candidate = candidates[index].copy()
            candidate["rerank_score"] = float(item.get("relevance_score", item.get("score", 0.0)))
            ordered.append(candidate)
        return ordered
