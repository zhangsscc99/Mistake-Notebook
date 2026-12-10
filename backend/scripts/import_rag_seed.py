#!/usr/bin/env python3
"""把 rag-seed 里的错题写入本地库，挂在演示账号 ragdemo 上。可重复执行。"""

import hashlib
import json
import os
import secrets
from datetime import datetime
from pathlib import Path

import pymysql

ROOT = Path(__file__).resolve().parents[1]
SEED_DIR = ROOT / "src" / "main" / "resources" / "rag-seed"
SKIP = {"golden.json"}
ENV_PATH = ROOT / ".env"
USERNAME = "ragdemo"
NICK = "检索演示"
PASSWORD = "ragdemo123"


def load_env(path: Path) -> dict:
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def hash_password(salt: str, password: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def load_questions() -> list:
    items = []
    paths = sorted(p for p in SEED_DIR.glob("*.json") if p.name not in SKIP)
    if not paths:
        raise SystemExit("rag-seed 里没有题目文件")
    for path in paths:
        batch = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(batch, list) or not batch:
            raise SystemExit(f"{path.name} 不是非空数组")
        items.extend(batch)
    keys = [item["key"] for item in items]
    if len(keys) != len(set(keys)):
        raise SystemExit("key 有重复")
    return items


def main() -> None:
    env = load_env(ENV_PATH)
    items = load_questions()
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
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username=%s", (USERNAME,))
            row = cur.fetchone()
            if row:
                user_id = row[0]
            else:
                salt = secrets.token_hex(16)
                cur.execute(
                    """
                    INSERT INTO users
                      (username, password_salt, password_hash, nick_name, avatar_url, stage,
                       coins, vip_expire_at, checkin_streak, checkin_last_day, checkin_total_days,
                       leaderboard_public, chat_day_key, chat_used_count, role, invite_code,
                       school, class_name, created_at, updated_at)
                    VALUES
                      (%s,%s,%s,%s,'','',0,'',0,'',0,0,'',0,'STUDENT','','','',%s,%s)
                    """,
                    (USERNAME, salt, hash_password(salt, PASSWORD), NICK, now, now),
                )
                user_id = cur.lastrowid

            cur.execute(
                "SELECT id FROM questions WHERE user_id=%s AND source='rag_seed' AND is_deleted=0",
                (user_id,),
            )
            old_ids = [r[0] for r in cur.fetchall()]
            if old_ids:
                cur.execute(
                    "DELETE FROM question_tags WHERE question_id IN %s",
                    (old_ids,),
                )
                cur.execute(
                    "DELETE FROM questions WHERE id IN %s",
                    (old_ids,),
                )

            golden = []
            for item in items:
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
                        item["content"],
                        item.get("image_url") or "",
                        int(item["categoryId"]),
                        item["category"],
                        item["difficulty"],
                        item["answer"],
                        item["analysis"],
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
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    out = SEED_DIR / "golden.json"
    out.write_text(json.dumps(golden, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"user_id={user_id} inserted={len(items)} golden={out}")


if __name__ == "__main__":
    main()
