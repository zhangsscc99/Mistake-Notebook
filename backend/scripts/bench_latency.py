#!/usr/bin/env python3
"""Measure single-client retrieval latency (cold of concurrency).

The bulk eval runs 10 clients in parallel, so its per-request time says nothing
about what one student experiences. This sends queries one at a time and reports
avg / P50 / P95 for the full retrieval path (dense + BM25 + RRF + rerank).

    python3 backend/scripts/bench_latency.py --limit 60
"""

from __future__ import annotations

import argparse
import json
import random
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "src/main/resources/rag-seed/golden.json"
OUT = ROOT / "src/main/resources/rag-seed/eval-latency.md"
URL = "http://127.0.0.1:8091/v1/compare"
USER_ID = "95"
TOKEN = "local-dev"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--seed", type=int, default=20261102)
    args = parser.parse_args()

    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    random.seed(args.seed)
    sample = random.sample(golden, min(args.limit, len(golden)))

    # Two warm-up calls so TLS / model / index pages are hot.
    for item in sample[:2]:
        body = json.dumps({"query": item["query"], "user_id": USER_ID, "top_k": 10}, ensure_ascii=False).encode()
        request = urllib.request.Request(
            URL, data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOKEN}
        )
        urllib.request.urlopen(request, timeout=120).read()

    times: list[float] = []
    server_ms: list[int] = []
    states: dict[str, int] = {}
    for item in sample:
        body = json.dumps({"query": item["query"], "user_id": USER_ID, "top_k": 10}, ensure_ascii=False).encode()
        request = urllib.request.Request(
            URL, data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOKEN}
        )
        started = time.time()
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.loads(response.read().decode())
        except Exception as exc:  # noqa: BLE001
            print(f"failed: {exc}")
            continue
        times.append((time.time() - started) * 1000)
        server_ms.append(int(data.get("retrieval_ms") or 0))
        state = str(data.get("rerank_state"))
        states[state] = states.get(state, 0) + 1

    if not times:
        raise SystemExit("没有成功的请求")

    def pct(values: list[float], q: float) -> float:
        ordered = sorted(values)
        return ordered[min(len(ordered) - 1, int(len(ordered) * q))]

    avg = sum(times) / len(times)
    lines = [
        "# 单并发检索延迟",
        "",
        f"- 样本：{len(times)} 条问法（`golden.json` 随机抽样，seed={args.seed}）",
        "- 口径：客户端总耗时（含 HTTP、embedding、BM25、RRF、精排），单请求串行发送",
        f"- 平均：{avg:.0f} ms；P50：{pct(times, 0.5):.0f} ms；P95：{pct(times, 0.95):.0f} ms；最慢：{max(times):.0f} ms",
        f"- >3s 的请求：{sum(1 for t in times if t > 3000)}/{len(times)}",
        f"- 服务端自报平均：{sum(server_ms)/len(server_ms):.0f} ms",
        f"- 精排状态分布：{states}",
        "",
    ]
    print("\n".join(lines))
    OUT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
