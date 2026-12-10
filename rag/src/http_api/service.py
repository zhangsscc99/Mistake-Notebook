"""Query and index mistakes with the existing hybrid search pipeline."""

from __future__ import annotations

import hashlib
import os
import threading
import time
from dataclasses import replace
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.http_api.contracts import collection_for
from src.core.query_engine.dense_retriever import create_dense_retriever
from src.core.query_engine.hybrid_search import create_hybrid_search
from src.core.query_engine.query_processor import QueryProcessor
from src.core.query_engine.sparse_retriever import create_sparse_retriever
from src.core.settings import Settings, load_settings
from src.core.trace import TraceCollector, TraceContext
from src.core.types import Chunk
from src.ingestion.embedding.sparse_encoder import SparseEncoder
from src.ingestion.storage.bm25_indexer import BM25Indexer
from src.ingestion.storage.vector_upserter import VectorUpserter
from src.libs.embedding.embedding_factory import EmbeddingFactory
from src.libs.vector_store.vector_store_factory import VectorStoreFactory

MAX_TEXT = 8000


def _question_ids(items: List[Any]) -> List[str]:
    ids = []
    for item in items:
        metadata = getattr(item, "metadata", None) or {}
        question_id = str(metadata.get("question_id") or "")
        if question_id:
            ids.append(question_id)
    return ids


def _citation(index: int, item: Any) -> Dict[str, Any]:
    metadata = item.metadata or {}
    body = item.text or metadata.get("text") or ""
    return {
        "index": index,
        "chunk_id": item.chunk_id,
        "question_id": metadata.get("question_id", ""),
        "title": metadata.get("title") or "错题",
        "text": body[:1200],
        "snippet": body.replace("\n", " ")[:180],
        "score": round(float(item.score), 4),
        "image_url": metadata.get("image_url") or "",
    }


def apply_dashscope_embedding(settings: Settings) -> Settings:
    """Point chat, vision, and embedding at DashScope when a key is in the environment.

    The checked-in settings.yaml still has placeholder Azure values. The key
    stays in the environment and is not written back to the file.
    """
    key = os.environ.get("DASHSCOPE_API_KEY") or os.environ.get("AI_ALIYUN_API_KEY")
    if not key:
        return settings
    base_url = os.environ.get(
        "DASHSCOPE_BASE_URL",
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    ).rstrip("/")
    chat_model = os.environ.get("AI_ALIYUN_MODEL", "qwen-plus")
    vision_model = os.environ.get("DASHSCOPE_VISION_MODEL", "qwen3-vl-plus")
    embed_model = os.environ.get("RAG_EMBEDDING_MODEL", "text-embedding-v3")
    dimensions = int(os.environ.get("RAG_EMBEDDING_DIMENSIONS", "1024"))
    llm = replace(
        settings.llm,
        provider="openai",
        model=chat_model,
        api_key=key,
        base_url=base_url,
        azure_endpoint=None,
        api_version=None,
        deployment_name=None,
    )
    vision = replace(
        settings.vision_llm,
        provider="openai",
        model=vision_model,
        api_key=key,
        base_url=base_url,
        azure_endpoint=None,
        api_version=None,
        deployment_name=None,
    )
    embedding = replace(
        settings.embedding,
        provider="openai",
        model=embed_model,
        dimensions=dimensions,
        api_key=key,
        base_url=base_url,
        azure_endpoint=None,
        api_version=None,
        deployment_name=None,
    )
    rerank_model = os.environ.get("RAG_RERANK_MODEL", "gte-rerank-v2")
    rerank = replace(
        settings.rerank,
        enabled=True,
        provider="dashscope",
        model=rerank_model,
        top_k=10,
    )
    return replace(settings, llm=llm, vision_llm=vision, embedding=embedding, rerank=rerank)


class KnowledgeHttpService:
    """One collection per student. Hybrid search is the same code as scripts/query.py."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._engines: Dict[str, Any] = {}
        self._sparse = SparseEncoder()
        self._reranker_instance = None
        self._lock = threading.Lock()
        self._uploads = Path(os.environ.get(
            "MISTAKE_UPLOADS_DIR",
            "/Users/yanqinluo/Desktop/Mistake-Notebook/backend/uploads",
        ))

    @classmethod
    def from_env(cls) -> "KnowledgeHttpService":
        settings = apply_dashscope_embedding(load_settings())
        return cls(settings)

    def health(self) -> Dict[str, Any]:
        key = self.settings.embedding.api_key or ""
        ready = bool(key) and "YOUR_API_KEY" not in key
        return {
            "status": "ok",
            "embedding_ready": ready,
            "embedding_model": self.settings.embedding.model,
        }

    def query(self, query: str, user_id: str, top_k: int = 3, mode: str = "rerank") -> Dict[str, Any]:
        text = (query or "").strip()
        if not text:
            raise ValueError("query 不能为空")
        collection = collection_for(user_id)
        top_k = max(1, min(int(top_k), 10))
        mode = mode if mode in {"dense", "hybrid", "rerank"} else "rerank"
        started = time.monotonic()
        hybrid, _store = self._engine(collection)
        trace = TraceContext(trace_type="query")
        with self._lock:
            previous_dense = hybrid.config.enable_dense
            previous_sparse = hybrid.config.enable_sparse
            hybrid.config.enable_dense = True
            hybrid.config.enable_sparse = mode != "dense"
            try:
                detail = hybrid.search(
                    query=text,
                    top_k=max(top_k, int(getattr(self.settings.retrieval, "fusion_top_k", 10))),
                    filters={"user_id": str(user_id)},
                    trace=trace,
                    return_details=True,
                )
            finally:
                hybrid.config.enable_dense = previous_dense
                hybrid.config.enable_sparse = previous_sparse
        fused = list(detail.results or [])
        before_ids = _question_ids(fused)
        results = fused
        rerank_state = "none"
        if mode == "rerank":
            reranker = self._reranker()
            if reranker.is_enabled and results:
                try:
                    reranked = reranker.rerank(query=text, results=results, top_k=top_k, trace=trace)
                    results = list(reranked.results or results)
                    rerank_state = "fallback" if reranked.used_fallback else reranked.reranker_type
                except Exception as exc:
                    rerank_state = "fallback"
                    trace.metadata["rerank_error"] = str(exc)
        TraceCollector().collect(trace)
        shown = results[:top_k]
        citations = [_citation(index, item) for index, item in enumerate(shown, start=1)]
        elapsed_ms = int((time.monotonic() - started) * 1000)
        return {
            "collection": collection,
            "citations": citations,
            "trace": {
                "dense_count": len(detail.dense_results or []),
                "sparse_count": len(detail.sparse_results or []),
                "fusion_count": len(fused),
                "used_fallback": bool(detail.used_fallback),
                "dense_error": detail.dense_error,
                "sparse_error": detail.sparse_error,
                "rerank": rerank_state,
                "rrf_k": int(getattr(self.settings.retrieval, "rrf_k", 60)),
                "mode": mode,
                "retrieval_ms": elapsed_ms,
                "rerank_before": before_ids[:top_k],
                "rerank_after": _question_ids(shown),
            },
        }

    def compare(self, query: str, user_id: str, top_k: int = 10) -> Dict[str, Any]:
        """同一问法上返回只向量、混合、混合加精排的题号顺序，供前后对比。"""
        text = (query or "").strip()
        if not text:
            raise ValueError("query 不能为空")
        collection = collection_for(user_id)
        top_k = max(1, min(int(top_k), 10))
        hybrid, _store = self._engine(collection)
        trace = TraceContext(trace_type="query")
        started = time.monotonic()
        with self._lock:
            detail = hybrid.search(
                query=text,
                top_k=top_k,
                filters={"user_id": str(user_id)},
                trace=trace,
                return_details=True,
            )
        fused = list(detail.results or [])
        rerank_state = "none"
        reranked_items = fused
        reranker = self._reranker()
        if reranker.is_enabled and fused:
            try:
                reranked = reranker.rerank(query=text, results=fused, top_k=top_k, trace=trace)
                reranked_items = list(reranked.results or fused)
                rerank_state = "fallback" if reranked.used_fallback else reranked.reranker_type
            except Exception as exc:
                rerank_state = "fallback"
                trace.metadata["rerank_error"] = str(exc)
        return {
            "dense": _question_ids(detail.dense_results or [])[:top_k],
            "hybrid": _question_ids(fused)[:top_k],
            "rerank": _question_ids(reranked_items)[:top_k],
            "rerank_state": rerank_state,
            "retrieval_ms": int((time.monotonic() - started) * 1000),
            "collection": collection,
        }

    def upsert_mistake(
        self,
        user_id: str,
        question_id: str,
        content: str,
        answer: str = "",
        analysis: str = "",
        tags: Optional[List[str]] = None,
        category: str = "",
        image_url: str = "",
    ) -> Dict[str, Any]:
        if not str(question_id).strip():
            raise ValueError("question_id 不能为空")
        stem = (content or "").strip()
        if not stem:
            raise ValueError("content 不能为空")
        collection = collection_for(user_id)
        tag_text = "、".join(tag for tag in (tags or []) if tag)
        caption = self._caption_image(image_url)
        parts = [
            f"题干：{stem}",
            f"答案：{(answer or '').strip()}",
            f"解析：{(analysis or '').strip()}",
            f"知识点：{tag_text or category or '未标注'}",
        ]
        if caption:
            parts.append(f"配图描述：{caption}")
        body = "\n".join(parts).strip()[:MAX_TEXT]
        title = stem.replace("\n", " ")[:40]
        source_path = f"question:{question_id}"
        metadata = {
            "source_path": source_path,
            "chunk_index": 0,
            "doc_type": "mistake",
            "question_id": str(question_id),
            "user_id": str(user_id),
            "title": title,
            "category": category or "",
            "tags": tag_text,
            "image_url": image_url or "",
        }
        chunk = Chunk(id="pending", text=body, metadata=metadata)
        _hybrid, store = self._engine(collection)
        upserter = VectorUpserter(self.settings, collection_name=collection)
        chunk_id = upserter._generate_chunk_id(chunk)
        chunk = Chunk(id=chunk_id, text=body, metadata=metadata)
        source_hash = hashlib.sha256(source_path.encode("utf-8")).hexdigest()[:8]

        store.delete_by_metadata({"question_id": str(question_id)})
        indexer = BM25Indexer(index_dir=f"data/db/bm25/{collection}")
        indexer.remove_document(source_hash, collection)

        embedding = EmbeddingFactory.create(self.settings)
        vectors = embedding.embed([body])
        upserter.upsert([chunk], vectors)
        stats = self._sparse.encode([chunk])
        indexer.add_documents(stats, collection=collection, doc_id=source_hash)
        return {
            "collection": collection,
            "chunk_id": chunk_id,
            "question_id": str(question_id),
            "captioned": bool(caption),
        }

    def delete_mistake(self, user_id: str, question_id: str) -> Dict[str, Any]:
        if not str(question_id).strip():
            raise ValueError("question_id 不能为空")
        collection = collection_for(user_id)
        _hybrid, store = self._engine(collection)
        source_path = f"question:{question_id}"
        source_hash = hashlib.sha256(source_path.encode("utf-8")).hexdigest()[:8]
        store.delete_by_metadata({"question_id": str(question_id)})
        indexer = BM25Indexer(index_dir=f"data/db/bm25/{collection}")
        indexer.remove_document(source_hash, collection)
        return {"collection": collection, "question_id": str(question_id), "deleted": True}

    def _caption_image(self, image_url: str) -> str:
        raw = (image_url or "").strip()
        if not raw.startswith("/uploads/"):
            return ""
        path = self._uploads / raw.split("/uploads/", 1)[1]
        if not path.is_file():
            return ""
        try:
            from src.libs.llm.base_vision_llm import ImageInput
            from src.libs.llm.llm_factory import LLMFactory
            suffix = path.suffix.lower()
            mime = "image/jpeg" if suffix in {".jpg", ".jpeg"} else "image/png"
            vision = LLMFactory.create_vision_llm(self.settings)
            response = vision.chat_with_image(
                text="用两三句中文描述图里的图形、公式和手写内容，不要解题。",
                image=ImageInput(path=str(path), mime_type=mime),
            )
            return (getattr(response, "content", None) or str(response) or "").strip()[:500]
        except Exception:
            return ""

    def _reranker(self):
        if self._reranker_instance is None:
            from src.core.query_engine.reranker import create_core_reranker
            self._reranker_instance = create_core_reranker(settings=self.settings)
        return self._reranker_instance

    def _engine(self, collection: str):
        cached = self._engines.get(collection)
        if cached is not None:
            return cached
        vector_store = VectorStoreFactory.create(self.settings, collection_name=collection)
        embedding_client = EmbeddingFactory.create(self.settings)
        dense = create_dense_retriever(
            settings=self.settings,
            embedding_client=embedding_client,
            vector_store=vector_store,
        )
        bm25 = BM25Indexer(index_dir=f"data/db/bm25/{collection}")
        sparse = create_sparse_retriever(
            settings=self.settings,
            bm25_indexer=bm25,
            vector_store=vector_store,
        )
        sparse.default_collection = collection
        hybrid = create_hybrid_search(
            settings=self.settings,
            query_processor=QueryProcessor(),
            dense_retriever=dense,
            sparse_retriever=sparse,
        )
        cached = (hybrid, vector_store)
        self._engines[collection] = cached
        return cached
