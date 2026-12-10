#!/usr/bin/env python3
"""同一批口语问法上对比：只向量、混合检索、混合加精排。

支持断点续跑：每跑完一条就写入 eval-retrieval-details.jsonl，
下次启动会自动跳过已经跑过的 questionId。

    python3 eval_retrieval_compare.py --workers 4
    python3 eval_retrieval_compare.py --limit 200 --fresh
"""

from __future__ import annotations

import argparse
import json
import threading
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
GOLDEN = SEED / "golden.json"
DETAILS = SEED / "eval-retrieval-details.jsonl"
OUT = SEED / "eval-results.md"
URL = "http://127.0.0.1:8091/v1/compare"
HEALTH = "http://127.0.0.1:8091/health"
TOKEN = "local-dev"
USER_ID = "95"

lock = threading.Lock()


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


def rank_of(ids, expect):
    try:
        return ids.index(expect) + 1
    except ValueError:
        return None


def request(item: dict) -> dict:
    body = json.dumps(
        {"query": item["query"], "user_id": USER_ID, "top_k": 10},
        ensure_ascii=False,
    ).encode()
    req = urllib.request.Request(
        URL,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOKEN},
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode())
    expect = str(item["questionId"])
    return {
        "questionId": item["questionId"],
        "key": item.get("key"),
        "category": item.get("category"),
        "query": item["query"],
        "dense": rank_of(data.get("dense") or [], expect),
        "hybrid": rank_of(data.get("hybrid") or [], expect),
        "rerank": rank_of(data.get("rerank") or [], expect),
        "rerank_state": data.get("rerank_state"),
        "retrieval_ms": int(data.get("retrieval_ms") or 0),
    }


def load_done() -> dict[int, dict]:
    done = {}
    if not DETAILS.exists():
        return done
    for line in DETAILS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        if row.get("error"):
            continue
        done[int(row["questionId"])] = row
    return done


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()

    try:
        with urllib.request.urlopen(HEALTH, timeout=5) as resp:
            health = json.loads(resp.read().decode())
        if health.get("status") != "ok":
            raise SystemExit(f"RAG 服务状态异常：{health}")
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"RAG 服务不可用：{exc}") from exc

    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    if args.limit:
        golden = golden[: args.limit]
    if args.fresh and DETAILS.exists():
        DETAILS.unlink()
    done = load_done()
    todo = [item for item in golden if int(item["questionId"]) not in done]
    print(f"golden={len(golden)} done={len(done)} todo={len(todo)}", flush=True)

    failed = 0
    started = time.time()
    if todo:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(request, item): item for item in todo}
            for index, future in enumerate(as_completed(futures), 1):
                item = futures[future]
                try:
                    row = future.result()
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    row = {
                        "questionId": item["questionId"],
                        "key": item.get("key"),
                        "category": item.get("category"),
                        "query": item["query"],
                        "dense": None,
                        "hybrid": None,
                        "rerank": None,
                        "error": str(exc)[:300],
                        "retrieval_ms": 0,
                    }
                with lock:
                    done[int(row["questionId"])] = row
                    with DETAILS.open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                if index % 50 == 0 or index == len(todo):
                    elapsed = time.time() - started
                    rate = index / elapsed if elapsed else 0
                    print(
                        f"progress {index}/{len(todo)} failed={failed} "
                        f"rate={rate:.1f}/s eta={(len(todo)-index)/rate/60 if rate else 0:.1f}min",
                        flush=True,
                    )

    rows = [done[int(item["questionId"])] for item in golden if int(item["questionId"]) in done]
    dense, hybrid, rerank = metric(rows, "dense"), metric(rows, "hybrid"), metric(rows, "rerank")
    elapsed = [row.get("retrieval_ms") or 0 for row in rows if row.get("retrieval_ms")]
    avg_ms = int(sum(elapsed) / len(elapsed)) if elapsed else 0
    sorted_ms = sorted(elapsed)
    p95 = sorted_ms[int(len(sorted_ms) * 0.95)] if sorted_ms else 0
    fallback = sum(1 for row in rows if row.get("rerank_state") == "fallback")
    errors = sum(1 for row in rows if row.get("error"))

    lines = [
        "# 错题检索前后对比",
        "",
        f"- 账号：`ragdemo`（user_id={USER_ID}）",
        f"- 评测集：`golden.json`，{len(rows)} 条口语问法",
        "- 向量：`text-embedding-v3`。关键词：BM25。融合：RRF。精排：服务端配置的 DashScope 排序模型。",
        "- 入库单位：一道题一条。",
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
        f"精排回退次数：{fallback}/{len(rows)}。请求失败：{errors}。",
        f"平均检索耗时：{avg_ms} ms；P95：{p95} ms。",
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
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()
