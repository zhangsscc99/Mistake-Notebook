#!/usr/bin/env python3
"""One-shot status report for the RAG seed-data pipeline.

    python3 backend/scripts/status.py

Reads only local files (plus a best-effort MySQL / RAG health probe) so it is
cheap to run at any point. Use it to answer "现在做到哪一步了".
"""

from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
FINAL = SEED / "final"
TARGET = 5000


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def audit_rows() -> list[dict]:
    rows = []
    path = FINAL / "audit.jsonl"
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                rows.append(json.loads(line))
            except Exception:
                pass
    return rows


def running(pattern: str) -> list[str]:
    try:
        out = subprocess.run(["pgrep", "-fl", pattern], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return []
    return [line for line in out.splitlines() if "status.py" not in line]


def mysql_count() -> str:
    env = {}
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env[key.strip()] = value.strip().strip('"').strip("'")
    try:
        import pymysql

        conn = pymysql.connect(
            host=env.get("DB_HOST", "localhost"),
            port=int(env.get("DB_PORT", "3306")),
            user=env.get("DB_USERNAME", "root"),
            password=env.get("DB_PASSWORD", ""),
            database=env.get("DB_NAME", "mistake_notebook"),
            connect_timeout=3,
        )
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM questions WHERE source='rag_seed' AND is_deleted=0"
            )
            count = cur.fetchone()[0]
        conn.close()
        return f"{count} 条 rag_seed 题在 MySQL"
    except Exception as exc:  # noqa: BLE001
        return f"MySQL 查询失败：{exc}"


def rag_health() -> str:
    try:
        with urllib.request.urlopen("http://127.0.0.1:8091/health", timeout=3) as resp:
            data = json.loads(resp.read().decode())
        return f"RAG 服务在线：{data.get('status')}"
    except Exception:
        return "RAG 服务未启动（8091）"


def main() -> None:
    print(f"# RAG 造数据流水线状态（{datetime.now():%Y-%m-%d %H:%M:%S}）\n")

    base = load_json(FINAL / "dataset.json") or []
    replacements = []
    for path in sorted(glob.glob(str(FINAL / "replacement-*.json"))):
        replacements.extend(load_json(Path(path)) or [])
    reviewed = load_json(FINAL / "dataset-reviewed.json") or []
    final = load_json(FINAL / "dataset-final.json") or []
    rows = audit_rows()

    current_keys = {item["key"] for item in base + replacements}
    audit = {row["key"]: row for row in rows if row["key"] in current_keys}
    verdicts = Counter(row["verdict"] for row in audit.values())
    errors = sum(1 for row in audit.values() if str(row.get("reason", "")).startswith("audit_error"))

    print("## 数据量")
    print(f"- 基础题 dataset.json：{len(base)}")
    print(f"- 替换题 replacement-*.json：{len(replacements)}（{len(base) + len(replacements)} 待审）")
    print(f"- 已审计：{len(audit)}，未审：{len(current_keys) - len(audit)}")
    print(f"- 审计结论：correct {verdicts['correct']} / wrong {verdicts['wrong']} / uncertain {verdicts['uncertain']}（其中接口报错 {errors}）")
    if reviewed:
        print(f"- 过滤后 dataset-reviewed.json：{len(reviewed)}")
    if final:
        print(f"- 最终 dataset-final.json：{len(final)} / 目标 {TARGET}")
    print()

    print("## 进程")
    for label, pattern in (
        ("生成", "gen_replacement.py|gen_wave"),
        ("审计", "audit_correctness.py"),
        ("入库", "import_final.py|bulk_reindex_mistakes.py"),
        ("评测", "eval_retrieval_compare.py|eval_answer_quality.py|run_retrieval_watchdog.py"),
    ):
        procs = running(pattern)
        print(f"- {label}：{procs[0].split()[0] if procs else '未运行'}")
    print()

    print("## 环境")
    print(f"- {mysql_count()}")
    print(f"- {rag_health()}")
    print()

    log = ROOT / "backend/scripts/audit.log"
    if log.exists():
        tail = [line for line in log.read_text(encoding="utf-8").splitlines() if line.strip()][-1:]
        print(f"## 审计日志末行\n- {tail[0] if tail else '空'}\n")

    if not final:
        print("## 下一步\n- 等审计跑完 → apply_quality.py → finalize_dataset.py → import_final.py → bulk_reindex")
    elif len(final) < TARGET:
        print("## 下一步\n- 数据量不足 5,000，需要再补生成")
    else:
        print("## 下一步\n- 重建索引 → 跑 eval_retrieval_compare.py / eval_answer_quality.py")


if __name__ == "__main__":
    main()
