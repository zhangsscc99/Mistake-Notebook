#!/usr/bin/env python3
"""Judge whether a generated replacement query leaks its answer.

The round-5/6 human-style reviews found that ~10% of replacement queries state
the answer (or the correct option's content) before asking "why", which makes
retrieval look better than it is. Substring rules only catch a fraction, so
this runs a cheap qwen-plus yes/no judge over every replacement item.

    python3 backend/scripts/check_query_leak.py --workers 8

Writes quality/round6-leak.jsonl, resumable by key.
"""

from __future__ import annotations

import argparse
import glob
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import audit_correctness as A  # reuses .env loading + JSON chat helper

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
FINAL = SEED / "final"
QUALITY = SEED / "quality"
OUT = QUALITY / "round6-leak.jsonl"
MODEL = "qwen-plus"

lock = threading.Lock()


def prompt_for(item: dict) -> str:
    return (
        "你是错题本检索数据质检员。下面是一道题、它的参考答案，以及一条模拟学生口语提问的 query。\n"
        "判断这条 query 有没有「泄露答案」：query 已经把答案本身、正确选项的内容或关键结论说出来了"
        "（例如答案 A 是 freezing，query 问“为什么这里用 freezing”；或答案「东交民巷」，query 写"
        "“外国在东交民巷驻军说明什么”），然后再问“为什么/是不是”。\n"
        "不算泄露的情况：query 只重复题干的条件、数据、术语；query 是一般性的“这题怎么想/考什么”；"
        "选择题 query 只说“选哪个”。\n"
        "只输出一个 JSON 对象，不要 markdown：{\"leak\": true|false, \"why\": \"一句话理由\"}\n\n"
        f"题目：{item['content']}\n"
        f"参考答案：{item['answer']}\n"
        f"query：{item['query']}"
    )


def chat(prompt: str) -> dict:
    import urllib.request

    body = json.dumps(
        {
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "max_tokens": 200,
        },
        ensure_ascii=False,
    ).encode()
    request = urllib.request.Request(
        A.BASE_URL + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + A.API_KEY},
    )
    delay = 2
    last = "unknown"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = json.loads(response.read().decode())
            text = data["choices"][0]["message"]["content"].strip()
            text = re.sub(r"^```(?:json)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
            start, end = text.find("{"), text.rfind("}")
            if start < 0 or end < start:
                raise ValueError("no json")
            return json.loads(text[start : end + 1])
        except Exception as exc:  # noqa: BLE001
            last = str(exc)[:200]
            if attempt < 3:
                time.sleep(delay)
                delay = min(delay * 2, 15)
    return {"leak": False, "why": "judge_error: " + last}


def judge(item: dict) -> dict:
    parsed = chat(prompt_for(item))
    return {
        "key": item["key"],
        "category": item["category"],
        "leak": bool(parsed.get("leak")),
        "why": str(parsed.get("why") or "")[:200],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()

    items = []
    for path in sorted(glob.glob(str(FINAL / "replacement-*.json"))):
        items.extend(json.loads(Path(path).read_text(encoding="utf-8")))
    if args.limit:
        items = items[: args.limit]

    done = set()
    if OUT.exists() and not args.fresh:
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    done.add(json.loads(line)["key"])
                except Exception:  # noqa: BLE001
                    pass
    todo = [item for item in items if item["key"] not in done]
    print(f"items={len(items)} done={len(done)} todo={len(todo)}", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(judge, item): item for item in todo}
        for index, future in enumerate(as_completed(futures), 1):
            item = futures[future]
            try:
                row = future.result()
            except Exception as exc:  # noqa: BLE001
                row = {"key": item["key"], "category": item["category"], "leak": False, "why": f"error: {exc}"[:200]}
            with lock:
                with OUT.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            if index % 100 == 0:
                print(f"judged {index}/{len(todo)}", flush=True)


if __name__ == "__main__":
    main()
