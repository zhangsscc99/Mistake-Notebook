#!/usr/bin/env python3
"""Rebuild a student's mistakes collection in Chroma + BM25 from MySQL, in bulk.

The per-document /v1/documents path rebuilds the whole BM25 index on every
upsert, which is O(n^2) and too slow for 8,000 documents. This script clears
the collection and rebuilds both indexes once.

Run with the HTTP service stopped:

    .venv/bin/python scripts/bulk_reindex_mistakes.py --user 95
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import pymysql

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.core.settings import load_settings  # noqa: E402
from src.core.types import Chunk  # noqa: E402
from src.http_api.service import apply_dashscope_embedding  # noqa: E402
from src.ingestion.embedding.sparse_encoder import SparseEncoder  # noqa: E402
from src.ingestion.storage.bm25_indexer import BM25Indexer  # noqa: E402
from src.ingestion.storage.vector_upserter import VectorUpserter  # noqa: E402
from src.libs.embedding.embedding_factory import EmbeddingFactory  # noqa: E402
from src.libs.vector_store.vector_store_factory import VectorStoreFactory  # noqa: E402

ENV_PATH = Path("/Users/yanqinluo/Desktop/Mistake-Notebook/backend/.env")
MAX_TEXT = 8000


def load_env(path: Path) -> dict:
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def fetch_questions(user_id: int) -> list[dict]:
    env = load_env(ENV_PATH)
    conn = pymysql.connect(
        host=env.get("DB_HOST", "localhost"),
        port=int(env.get("DB_PORT", "3306")),
        user=env.get("DB_USERNAME", "root"),
        password=env.get("DB_PASSWORD", ""),
        database=env.get("DB_NAME", "mistake_notebook"),
        charset="utf8mb4",
    )
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cur:
            cur.execute(
                """
                SELECT id, content, ai_answer, ai_analysis, category, image_url, difficulty
                FROM questions
                WHERE user_id=%s AND is_deleted=0
                ORDER BY id
                """,
                (user_id,),
            )
            rows = cur.fetchall()
            cur.execute(
                """
                SELECT qt.question_id, qt.tag
                FROM question_tags qt
                JOIN questions q ON q.id = qt.question_id
                WHERE q.user_id=%s AND q.is_deleted=0
                """,
                (user_id,),
            )
            tags: dict[int, list[str]] = {}
            for row in cur.fetchall():
                tags.setdefault(row["question_id"], []).append(row["tag"])
    finally:
        conn.close()
    for row in rows:
        row["tags"] = tags.get(row["id"], [])
    return rows


def build_chunk(row: dict, user_id: int) -> Chunk:
    tag_text = "、".join(tag for tag in row["tags"] if tag)
    parts = [
        f"题干：{(row['content'] or '').strip()}",
        f"答案：{(row['ai_answer'] or '').strip()}",
        f"解析：{(row['ai_analysis'] or '').strip()}",
        f"知识点：{tag_text or row['category'] or '未标注'}",
    ]
    body = "\n".join(parts).strip()[:MAX_TEXT]
    source_path = f"question:{row['id']}"
    metadata = {
        "source_path": source_path,
        "chunk_index": 0,
        "doc_type": "mistake",
        "question_id": str(row["id"]),
        "user_id": str(user_id),
        "title": (row["content"] or "").replace("\n", " ")[:40],
        "category": row["category"] or "",
        "tags": tag_text,
        "image_url": row["image_url"] or "",
    }
    source_hash = hashlib.sha256(source_path.encode("utf-8")).hexdigest()[:8]
    content_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()[:8]
    chunk_id = f"{source_hash}_0000_{content_hash}"
    return Chunk(id=chunk_id, text=body, metadata=metadata)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", type=int, default=95)
    parser.add_argument("--batch", type=int, default=10)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    rows = fetch_questions(args.user)
    if args.limit:
        rows = rows[: args.limit]
    print(f"questions user={args.user}: {len(rows)}", flush=True)
    if not rows:
        raise SystemExit("没有可索引的题目")

    chunks = [build_chunk(row, args.user) for row in rows]
    lengths = [len(chunk.text) for chunk in chunks]
    print(
        f"chunks={len(chunks)} text_len avg={sum(lengths)//len(lengths)} "
        f"max={max(lengths)} min={min(lengths)}",
        flush=True,
    )
    if args.dry_run:
        print("dry-run, not writing", flush=True)
        return

    settings = apply_dashscope_embedding(load_settings())
    collection = f"mistakes-{args.user}"

    store = VectorStoreFactory.create(settings, collection_name=collection)
    store.clear(collection_name=collection)
    print(f"cleared {collection}", flush=True)

    embedding = EmbeddingFactory.create(settings)
    upserter = VectorUpserter(settings, collection_name=collection)
    started = time.time()
    for index in range(0, len(chunks), args.batch):
        batch = chunks[index : index + args.batch]
        delay = 3
        for attempt in range(6):
            try:
                vectors = embedding.embed([chunk.text for chunk in batch])
                upserter.upsert(batch, vectors)
                break
            except Exception as exc:  # noqa: BLE001
                if attempt == 5:
                    raise
                print(f"batch {index} failed: {exc}; retry in {delay}s", flush=True)
                time.sleep(delay)
                delay = min(delay * 2, 30)
        done = min(index + args.batch, len(chunks))
        if done % 200 < args.batch or done == len(chunks):
            elapsed = time.time() - started
            rate = done / elapsed if elapsed else 0
            print(f"embedded {done}/{len(chunks)} ({rate:.1f}/s)", flush=True)

    print("building BM25 index", flush=True)
    sparse = SparseEncoder()
    stats = sparse.encode(chunks)
    index_dir = f"data/db/bm25/{collection}"
    BM25Indexer(index_dir=index_dir).build(stats, collection=collection)
    print(
        f"done collection={collection} docs={len(chunks)} "
        f"elapsed={time.time() - started:.1f}s",
        flush=True,
    )


if __name__ == "__main__":
    main()
