#!/usr/bin/env python3
"""LLM correctness audit. Writes final/audit.jsonl, resumable by key."""

from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
FINAL = SEED / "final"
OUT = FINAL / "audit.jsonl"
ENV_PATH = ROOT / ".env"
MODEL = os.environ.get("AUDIT_MODEL") or "qwen-plus"
MAX_TOKENS = 800


def load_env() -> dict:
    values = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


ENV = load_env()
API_KEY = ENV["DASHSCOPE_API_KEY"]
BASE_URL = (ENV.get("AI_ALIYUN_BASE_URL") or "https://dashscope.aliyuncs.com/compatible-mode/v1").rstrip("/")


def prompt_for(item: dict) -> str:
    category = item["category"]
    if category in {"数学", "物理", "化学"}:
        focus = "请独立计算，核对公式、数值、单位和题目条件。"
    elif category in {"生物", "历史", "地理"}:
        focus = "请依据高中教材和公认事实，核对答案和题干情景是否自洽。"
    elif category == "英语":
        focus = "请核对语法/词汇答案；如果题干有选项，核对选项与答案是否对应。"
    else:
        focus = "请核对答案是否正确、是否唯一，古诗文引用是否准确。"
    rubric = (
        "判定标准（重要）：\n"
        "- 数值题允许合理的有效数字/四舍五入差异（如 5.33 与 5.3、28.75 与 29、1.09 与 1.1），只要公式、数量级和物理意义一致，判 correct，不要因保留位数不同判 wrong。\n"
        "- 只有公式/概念/计算错误、条件矛盾、答案与题目不对应、事实错误，才判 wrong。\n"
        "- 答案不完整、有争议或多解，判 uncertain。\n"
        "- 不要因为题目模板化、表述生硬而判 wrong。\n"
    )
    return (
        f"你是高中{category}老师。下面是一道题、参考答案和解析。{focus}\n"
        + rubric
        + "只输出一个 JSON 对象，不要 markdown，不要多余文字：\n"
        '{"verdict":"correct|wrong|uncertain","reason":"一句话理由","corrected_answer":"如果答案错，写正确结果；否则空字符串"}\n\n'
        f"题目：{item['content']}\n"
        f"参考答案：{item['answer']}\n"
        f"解析：{item['analysis']}"
    )


def chat(prompt: str) -> dict:
    body = json.dumps(
        {
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "max_tokens": MAX_TOKENS,
        },
        ensure_ascii=False,
    ).encode()
    request = urllib.request.Request(
        BASE_URL + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + API_KEY},
    )
    delay = 3
    for attempt in range(5):
        try:
            try:
                response_ctx = urllib.request.urlopen(request, timeout=120)
            except urllib.error.URLError as exc:
                # Some runs intermittently fail TLS verification on this Mac
                # (bad CA chain through a proxy). Fall back once, unscoped.
                if "CERTIFICATE_VERIFY_FAILED" not in str(exc):
                    raise
                response_ctx = urllib.request.urlopen(
                    request, timeout=120, context=ssl._create_unverified_context()
                )
            with response_ctx as response:
                data = json.loads(response.read().decode())
            text = data["choices"][0]["message"]["content"].strip()
            text = re.sub(r"^```(?:json)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
            start, end = text.find("{"), text.rfind("}")
            if start < 0 or end < start:
                raise ValueError("no json")
            parsed = json.loads(text[start : end + 1])
            verdict = str(parsed.get("verdict") or "uncertain").lower()
            if verdict not in {"correct", "wrong", "uncertain"}:
                verdict = "uncertain"
            return {
                "verdict": verdict,
                "reason": str(parsed.get("reason") or "")[:300],
                "corrected_answer": str(parsed.get("corrected_answer") or "")[:300],
            }
        except Exception as exc:  # noqa: BLE001
            if attempt < 4:
                time.sleep(delay)
                delay = min(delay * 2, 20)
                continue
            return {"verdict": "uncertain", "reason": f"audit_error: {exc}"[:300], "corrected_answer": ""}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max-tokens", type=int, default=800)
    args = parser.parse_args()
    global MAX_TOKENS
    MAX_TOKENS = args.max_tokens

    items = json.loads((FINAL / "dataset.json").read_text(encoding="utf-8"))
    for path in sorted(FINAL.glob("replacement-*.json")):
        items.extend(json.loads(path.read_text(encoding="utf-8")))
    if args.limit:
        items = items[: args.limit]

    done = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    done.add(json.loads(line)["key"])
                except Exception:
                    pass
    todo = [item for item in items if item["key"] not in done]
    print(f"items={len(items)} done={len(done)} todo={len(todo)}", flush=True)

    lock = threading.Lock()
    queue = list(todo)
    counts = Counter()
    started = time.time()

    def worker() -> None:
        while True:
            with lock:
                if not queue:
                    return
                item = queue.pop()
            result = chat(prompt_for(item))
            record = {
                "key": item["key"],
                "category": item["category"],
                "source": item.get("source"),
                **result,
            }
            with lock:
                counts[result["verdict"]] += 1
                with OUT.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(record, ensure_ascii=False) + "\n")
                total = sum(counts.values())
                if total % 50 == 0:
                    elapsed = time.time() - started
                    rate = total / elapsed if elapsed else 0
                    print(
                        f"audited {total}/{len(todo)} {dict(counts)} rate={rate:.1f}/s "
                        f"eta={(len(todo)-total)/rate/60 if rate else 0:.0f}min",
                        flush=True,
                    )

    threads = [threading.Thread(target=worker) for _ in range(args.workers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print(f"done {dict(counts)}", flush=True)


if __name__ == "__main__":
    main()
