#!/usr/bin/env python3
"""Resume bulk indexing without clearing: skip question_ids already in Chroma."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from bulk_reindex_mistakes import build_chunk, fetch_questions  # noqa: E402
from src.core.settings import load_settings  # noqa: E402
from src.http_api.service import apply_dashscope_embedding  # noqa: E402
from src.ingestion.embedding.sparse_encoder import SparseEncoder  # noqa: E402
from src.ingestion.storage.bm25_indexer import BM25Indexer  # noqa: E402
from src.ingestion.storage.vector_upserter import VectorUpserter  # noqa: E402
from src.libs.embedding.embedding_factory import EmbeddingFactory  # noqa: E402
from src.libs.vector_store.vector_store_factory import VectorStoreFactory  # noqa: E402


def main() -> None:
    user_id = 95
    rows = fetch_questions(user_id)
    chunks = [build_chunk(row, user_id) for row in rows]
    settings = apply_dashscope_embedding(load_settings())
    collection = f"mistakes-{user_id}"
    store = VectorStoreFactory.create(settings, collection_name=collection)
    existing_raw = store.collection.get(include=["metadatas"], limit=100000)
    existing = {
        str(meta.get("question_id"))
        for meta in (existing_raw.get("metadatas") or [])
        if meta
    }
    todo = [c for c in chunks if c.metadata["question_id"] not in existing]
    print(f"total={len(chunks)} existing={len(existing)} todo={len(todo)}", flush=True)

    embedding = EmbeddingFactory.create(settings)
    upserter = VectorUpserter(settings, collection_name=collection)
    for index in range(0, len(todo), 10):
        batch = todo[index : index + 10]
        ok = False
        for attempt in range(5):
            try:
                vectors = embedding.embed([c.text for c in batch])
                upserter.upsert(batch, vectors)
                ok = True
                break
            except Exception as exc:  # noqa: BLE001
                print(f"batch {index} attempt {attempt+1} failed: {exc}", flush=True)
                time.sleep(8 * (attempt + 1))
        if not ok:
            print("batch failed 5 times, exiting for watchdog restart", flush=True)
            return
        if (index + len(batch)) % 200 < 10:
            print(f"indexed {index + len(batch)}/{len(todo)}", flush=True)

    print("all batches done, building BM25", flush=True)
    stats = SparseEncoder().encode(chunks)
    BM25Indexer(index_dir=f"data/db/bm25/{collection}").build(stats, collection=collection)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
