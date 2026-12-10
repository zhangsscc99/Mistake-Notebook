#!/usr/bin/env python3
"""把 wave4-archive / wave4-new-* 追加进 MySQL，并合并 golden.json。

和 import_rag_seed.py 不同，这里只追加，不删除已有 rag_seed 题目，
所以不会打乱正在使用的 question_id。

    python3 import_wave4.py --dry-run
    python3 import_wave4.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from datetime import datetime
from pathlib import Path

import pymysql

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
ENV_PATH = ROOT / ".env"
MANIFEST = SEED / "wave4-imported.json"
GOLDEN = SEED / "golden.json"
USERNAME = "ragdemo"


def load_env(path: Path) -> dict:
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def load_items() -> list[dict]:
    items = []
    archive = SEED / "wave4-archive.json"
    if archive.exists():
        items.extend(json.loads(archive.read_text(encoding="utf-8")))
    for path in sorted(SEED.glob("wave4-new-*.json")):
        items.extend(json.loads(path.read_text(encoding="utf-8")))
    return items


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    env = load_env(ENV_PATH)
    items = load_items()
    if args.limit:
        items = items[: args.limit]
    print(f"items to import: {len(items)}", flush=True)

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = pymysql.connect(
        host=env.get("DB_HOST", "localhost"),
        port=int(env.get("DB_PORT", "3306")),
        user=env.get("DB_USERNAME", "root"),
        password=env.get("DB_PASSWORD", ""),
        database=env.get("DB_NAME", "mistake_notebook"),
        charset="utf8mb4",
        autocommit=False,
    )
    inserted = 0
    skipped = 0
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username=%s", (USERNAME,))
            row = cur.fetchone()
            if not row:
                raise SystemExit("找不到 ragdemo 账号")
            user_id = row[0]

            cur.execute("SELECT content FROM questions WHERE user_id=%s AND is_deleted=0", (user_id,))
            existing = {norm(item[0]) for item in cur.fetchall()}

            for item in items:
                key = item["key"]
                content = (item.get("content") or "").strip()
                if not content:
                    skipped += 1
                    continue
                if key in manifest:
                    query = item.get("query2") or item.get("query") or ""
                    if query:
                        manifest[key]["query"] = query
                    skipped += 1
                    continue
                if norm(content) in existing:
                    skipped += 1
                    continue
                cur.execute(
                    """
                    INSERT INTO questions
                      (user_id, is_variant, source_question_ids, source, class_id, content,
                       image_url, category_id, category, difficulty, ocr_confidence, ai_confidence,
                       ai_answer, ai_analysis, ai_status, ai_error, is_deleted, created_at, updated_at)
                    VALUES
                      (%s,0,'','rag_seed',NULL,%s,%s,%s,%s,%s,NULL,NULL,%s,%s,'COMPLETED',NULL,0,%s,%s)
                    """,
                    (
                        user_id,
                        content,
                        item.get("image_url") or "",
                        int(item["categoryId"]),
                        item["category"],
                        item.get("difficulty") or "MEDIUM",
                        item.get("answer") or "",
                        item.get("analysis") or "",
                        now,
                        now,
                    ),
                )
                question_id = cur.lastrowid
                for tag in item.get("tags") or []:
                    cur.execute(
                        "INSERT INTO question_tags (question_id, tag) VALUES (%s,%s)",
                        (question_id, tag),
                    )
                query = item.get("query2") or item.get("query") or ""
                manifest[key] = {
                    "questionId": question_id,
                    "category": item["category"],
                    "query": query,
                }
                existing.add(norm(content))
                inserted += 1
                if inserted % 100 == 0:
                    conn.commit()
                    print(f"inserted {inserted}", flush=True)

            if args.dry_run:
                conn.rollback()
                print(f"dry-run: inserted={inserted} skipped={skipped} (rolled back)", flush=True)
                return
            conn.commit()
            MANIFEST.write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            print(f"inserted={inserted} skipped={skipped} user_id={user_id}", flush=True)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    golden = json.loads(GOLDEN.read_text(encoding="utf-8")) if GOLDEN.exists() else []
    by_id = {str(item["questionId"]): item for item in golden}
    for key, info in manifest.items():
        query = (info.get("query") or "").strip()
        if not query:
            continue
        by_id[str(info["questionId"])] = {
            "questionId": info["questionId"],
            "key": key,
            "category": info["category"],
            "query": query,
        }
    merged = sorted(by_id.values(), key=lambda item: int(item["questionId"]))
    GOLDEN.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"golden.json entries: {len(merged)}", flush=True)


if __name__ == "__main__":
    main()
