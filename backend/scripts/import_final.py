#!/usr/bin/env python3
"""Replace ragdemo's rag_seed questions with final/dataset-final.json."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pymysql

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
FINAL = SEED / "final/dataset-final.json"
GOLDEN = SEED / "golden.json"
ENV_PATH = ROOT / ".env"
USERNAME = "ragdemo"


def load_env() -> dict:
    values = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def main() -> None:
    items = json.loads(FINAL.read_text(encoding="utf-8"))
    print(f"items={len(items)}", flush=True)
    env = load_env()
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
    golden = []
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username=%s", (USERNAME,))
            row = cur.fetchone()
            if not row:
                raise SystemExit("找不到 ragdemo")
            user_id = row[0]
            cur.execute(
                "SELECT id FROM questions WHERE user_id=%s AND source='rag_seed' AND is_deleted=0",
                (user_id,),
            )
            old_ids = [row[0] for row in cur.fetchall()]
            for start in range(0, len(old_ids), 500):
                chunk = old_ids[start : start + 500]
                cur.execute("DELETE FROM question_tags WHERE question_id IN %s", (chunk,))
                cur.execute("DELETE FROM questions WHERE id IN %s", (chunk,))
            print(f"deleted old={len(old_ids)}", flush=True)

            for index, item in enumerate(items, 1):
                cur.execute(
                    """
                    INSERT INTO questions
                      (user_id, is_variant, source_question_ids, source, class_id, content,
                       image_url, category_id, category, difficulty, ocr_confidence, ai_confidence,
                       ai_answer, ai_analysis, ai_status, ai_error, is_deleted, created_at, updated_at)
                    VALUES
                      (%s,0,'','rag_seed',NULL,%s,'',%s,%s,%s,NULL,NULL,%s,%s,'COMPLETED',NULL,0,%s,%s)
                    """,
                    (
                        user_id,
                        item["content"],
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
                golden.append(
                    {
                        "questionId": question_id,
                        "key": item["key"],
                        "category": item["category"],
                        "query": item["query"],
                    }
                )
                if index % 500 == 0:
                    conn.commit()
                    print(f"inserted {index}", flush=True)
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    GOLDEN.write_text(json.dumps(golden, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"done user_id={user_id} questions={len(golden)} golden={GOLDEN}", flush=True)


if __name__ == "__main__":
    main()
