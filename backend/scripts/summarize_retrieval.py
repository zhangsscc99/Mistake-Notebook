#!/usr/bin/env python3
"""Summarize eval-retrieval-details.jsonl with one query per normalized text."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
GOLDEN = SEED / "golden.json"
DETAILS = SEED / "eval-retrieval-details.jsonl"
OUT = SEED / "eval-results.md"


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def metric(rows: list[dict], key: str) -> dict:
    n = len(rows)
    hit1 = hit3 = hit10 = 0
    mrr = 0.0
    for row in rows:
        rank = row.get(key)
        if rank is None:
            continue
        if rank <= 1:
            hit1 += 1
        if rank <= 3:
            hit3 += 1
        if rank <= 10:
            hit10 += 1
        mrr += 1.0 / rank
    return {
        "hit1": hit1 / n,
        "hit3": hit3 / n,
        "hit10": hit10 / n,
        "mrr": mrr / n,
        "hit1_n": hit1,
        "hit3_n": hit3,
        "hit10_n": hit10,
    }


def main() -> None:
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    detail = {}
    for line in DETAILS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("error"):
            continue
        detail[int(row["questionId"])] = row

    seen = set()
    rows = []
    for item in golden:
        qid = int(item["questionId"])
        if qid not in detail:
            continue
        key = norm(item["query"])
        if key in seen:
            continue
        seen.add(key)
        rows.append(detail[qid])

    dense, hybrid, rerank = metric(rows, "dense"), metric(rows, "hybrid"), metric(rows, "rerank")
    elapsed = [row.get("retrieval_ms") or 0 for row in rows if row.get("retrieval_ms")]
    avg_ms = int(sum(elapsed) / len(elapsed)) if elapsed else 0
    sorted_ms = sorted(elapsed)
    p95 = sorted_ms[int(len(sorted_ms) * 0.95)] if sorted_ms else 0
    p50 = sorted_ms[int(len(sorted_ms) * 0.50)] if sorted_ms else 0
    fallback = sum(1 for row in rows if row.get("rerank_state") == "fallback")
    errors = sum(1 for row in rows if row.get("error"))

    lines = [
        "# 错题检索前后对比",
        "",
        "- 账号：`ragdemo`（user_id=95）",
        f"- 语料：8,000 道题；评测集 `golden.json`，去重后 **{len(rows)}** 条口语问法",
        f"（原始 {len(golden)} 条，重复问法只保留一条）",
        "- 向量：`text-embedding-v3`；关键词：BM25；融合：RRF；精排：`qwen3-rerank`。",
        "",
        "| 策略 | Hit@1 | Hit@3 | Hit@10 | MRR@10 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, item in (("只向量", dense), ("混合检索", hybrid), ("混合 + 精排", rerank)):
        lines.append(
            f"| {name} | {item['hit1_n']}/{len(rows)} = {item['hit1']:.3f} | "
            f"{item['hit3_n']}/{len(rows)} = {item['hit3']:.3f} | "
            f"{item['hit10_n']}/{len(rows)} = {item['hit10']:.3f} | {item['mrr']:.3f} |"
        )
    lines += [
        "",
        f"精排回退：{fallback}/{len(rows)}；请求失败：{errors}。",
        f"平均检索耗时：{avg_ms} ms；P50：{p50} ms；P95：{p95} ms。",
        "",
        "## 分科目（混合 + 精排）",
        "",
        "| 科目 | 条数 | Hit@1 | Hit@10 | MRR@10 |",
        "| --- | --- | --- | --- | --- |",
    ]
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_cat[row.get("category") or "未知"].append(row)
    for category in sorted(by_cat):
        item = metric(by_cat[category], "rerank")
        lines.append(
            f"| {category} | {len(by_cat[category])} | {item['hit1']:.3f} | "
            f"{item['hit10']:.3f} | {item['mrr']:.3f} |"
        )
    lines += [
        "",
        "简历可用的变化（只向量 → 混合 + 精排）：",
        f"- Hit@1：{dense['hit1']:.1%} → {rerank['hit1']:.1%}",
        f"- Hit@3：{dense['hit3']:.1%} → {rerank['hit3']:.1%}",
        f"- Hit@10：{dense['hit10']:.1%} → {rerank['hit10']:.1%}",
        f"- MRR@10：{dense['mrr']:.3f} → {rerank['mrr']:.3f}",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
