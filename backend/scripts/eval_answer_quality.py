#!/usr/bin/env python3
"""Answer-quality evaluation with Ragas Faithfulness + Answer Relevancy.

Run with the Ragas venv:
  /Users/.../MODULAR-RAG-MCP-SERVER-main/.venv-eval/bin/python \
      backend/scripts/eval_answer_quality.py --per-category 40 --workers 4

The script mirrors the app's answer prompt: retrieve top-3 mistakes from the
local RAG service, generate an answer with qwen-plus, then judge the answer
with Ragas (qwen-plus + text-embedding-v3).
"""

from __future__ import annotations

import argparse
import json
import random
import re
import threading
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

from openai import AsyncOpenAI, OpenAI
from ragas.embeddings import OpenAIEmbeddings
from ragas.llms import llm_factory
from ragas.metrics.collections import AnswerRelevancy, Faithfulness

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
GOLDEN = SEED / "golden.json"
ENV_PATH = ROOT / ".env"
OUT_JSONL = SEED / "eval-answer-details.jsonl"
OUT_MD = SEED / "eval-answer.md"
RAG_URL = "http://127.0.0.1:8091/v1/query"
RAG_TOKEN = "local-dev"
USER_ID = "95"
TOP_K = 3


def load_env(path: Path) -> dict:
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


ENV = load_env(ENV_PATH)
BASE_URL = ENV.get("AI_ALIYUN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
MODEL = ENV.get("AI_ALIYUN_MODEL", "qwen-plus")
API_KEY = ENV["DASHSCOPE_API_KEY"]


def retrieve(query: str) -> dict:
    body = json.dumps({"query": query, "user_id": USER_ID, "top_k": TOP_K}).encode()
    request = urllib.request.Request(
        RAG_URL,
        data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + RAG_TOKEN},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read().decode())


def build_prompt(citations: list[dict]) -> str:
    if not citations:
        return "你是一位耐心、专业的学习辅导老师，正在帮一位学生答疑。请用清晰、循序渐进的方式回答学生的问题。"
    block = ["【检索到的错题原文】"]
    for i, item in enumerate(citations, 1):
        block.append(f"[{i}] {item.get('title') or '错题'}")
        block.append(str(item.get("text") or ""))
    block.append("公式和答案优先引用上面的原文。原文里没有的数字不要编造。")
    return (
        "你是一位耐心、专业的学习辅导老师，正在帮一位学生答疑。"
        + "\n".join(block)
        + "\n\n可以使用分步骤说明，必要时给出关键公式与思路，语言简洁友好，不要使用 markdown 代码块。"
    )


def with_retry(fn, attempts: int = 3):
    last = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last = exc
            if i < attempts - 1:
                time.sleep(5 * (i + 1))
    raise last


def source_of(key: str | None) -> str:
    key = key or ""
    if key.startswith("w4a-"):
        return "archive"
    if key.startswith("w4-"):
        return "generated"
    return "curated"


def aggregate(results: list[dict], sample: dict[str, int]) -> str:
    ok = [r for r in results if r.get("faithfulness") is not None]
    faith = sum(r["faithfulness"] for r in ok) / len(ok) if ok else 0.0
    relev = sum(r["answer_relevancy"] for r in ok) / len(ok) if ok else 0.0
    errors = len(results) - len(ok)
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for r in ok:
        by_cat[r["category"]].append(r)
    lines = [
        "# 错题本回答质量评测",
        "",
        f"- 评测集：`golden.json` 分层抽样，总 {len(results)} 条",
        f"- 抽样：{', '.join(f'{k} {v}' for k, v in sample.items())}",
        f"- 生成模型：`{MODEL}`；评测模型：Ragas + `{MODEL}`；向量：`text-embedding-v3`",
        f"- 检索：`/v1/query`，top_k={TOP_K}",
        "",
        "| 指标 | 平均分 | 成功/总数 |",
        "| --- | --- | --- |",
        f"| Faithfulness | {faith:.3f} | {len(ok)}/{len(results)} |",
        f"| Answer Relevancy | {relev:.3f} | {len(ok)}/{len(results)} |",
        "",
        "## 分科目",
        "",
        "| 科目 | 条数 | Faithfulness | Answer Relevancy |",
        "| --- | --- | --- | --- |",
    ]
    for category in sorted(by_cat):
        rows = by_cat[category]
        f = sum(r["faithfulness"] for r in rows) / len(rows)
        a = sum(r["answer_relevancy"] for r in rows) / len(rows)
        lines.append(f"| {category} | {len(rows)} | {f:.3f} | {a:.3f} |")
    by_source: dict[str, list[dict]] = defaultdict(list)
    for r in ok:
        by_source[r["source"]].append(r)
    lines += [
        "",
        "## 按来源",
        "",
        "| 来源 | 条数 | Faithfulness | Answer Relevancy |",
        "| --- | --- | --- | --- |",
    ]
    for source in sorted(by_source):
        rows = by_source[source]
        f = sum(r["faithfulness"] for r in rows) / len(rows)
        a = sum(r["answer_relevancy"] for r in rows) / len(rows)
        lines.append(f"| {source} | {len(rows)} | {f:.3f} | {a:.3f} |")
    lines += [
        "",
        f"失败/空回答：{errors} 条。failures 含检索失败、空回答和 Ragas 调用失败。",
        "逐条结果见 `eval-answer-details.jsonl`。",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-category", type=int, default=40)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    seen_queries: set[str] = set()
    unique = []
    for item in golden:
        key = re.sub(r"\s+", "", item["query"] or "")
        if key in seen_queries:
            continue
        seen_queries.add(key)
        unique.append(item)
    print(f"golden={len(golden)} unique_queries={len(unique)}", flush=True)
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for item in unique:
        by_cat[item["category"]].append(item)
    random.seed(42)
    sample_items = []
    sample_count = {}
    for category, items in by_cat.items():
        picked = random.sample(items, min(args.per_category, len(items)))
        sample_items.extend(picked)
        sample_count[category] = len(picked)
    if args.limit:
        sample_items = sample_items[: args.limit]
    random.shuffle(sample_items)
    print(f"sample={len(sample_items)} {sample_count}", flush=True)

    lock = threading.Lock()
    queue = list(sample_items)
    results: list[dict] = []
    done = [0]

    def worker() -> None:
        client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
        async_client = AsyncOpenAI(api_key=API_KEY, base_url=BASE_URL)
        llm = llm_factory(MODEL, client=async_client, max_tokens=4096)
        embeddings = OpenAIEmbeddings(model="text-embedding-v3", client=async_client)
        faithfulness = Faithfulness(llm=llm)
        relevancy = AnswerRelevancy(llm=llm, embeddings=embeddings)
        while True:
            with lock:
                if not queue:
                    return
                item = queue.pop()
            query = item["query"]
            started = time.time()
            record = {
                "questionId": item["questionId"],
                "key": item.get("key"),
                "category": item["category"],
                "source": source_of(item.get("key")),
                "query": query,
                "faithfulness": None,
                "answer_relevancy": None,
            }
            try:
                data = retrieve(query)
                citations = data.get("citations") or []
                record["retrieved_ids"] = [str(c.get("question_id")) for c in citations]
                record["hit_at_3"] = str(item["questionId"]) in record["retrieved_ids"]
                system = build_prompt(citations)

                def generate():
                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=[
                            {"role": "system", "content": system},
                            {"role": "user", "content": query},
                        ],
                        temperature=0.6,
                        max_tokens=1200,
                    )
                    return (response.choices[0].message.content or "").strip()

                answer = with_retry(generate)
                record["answer"] = answer
                if not answer:
                    raise ValueError("empty answer")
                contexts = [str(c.get("text") or "") for c in citations] or [""]
                f = with_retry(
                    lambda: faithfulness.score(
                        user_input=query, response=answer, retrieved_contexts=contexts
                    )
                )
                a = with_retry(lambda: relevancy.score(user_input=query, response=answer))
                record["faithfulness"] = float(f.value)
                record["answer_relevancy"] = float(a.value)
            except Exception as exc:  # noqa: BLE001
                record["error"] = str(exc)[:300]
            record["elapsed_ms"] = int((time.time() - started) * 1000)
            with lock:
                results.append(record)
                done[0] += 1
                with OUT_JSONL.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(record, ensure_ascii=False) + "\n")
                if done[0] % 10 == 0:
                    print(f"done {done[0]}/{len(sample_items)}", flush=True)

    workers = [threading.Thread(target=worker) for _ in range(args.workers)]
    for thread in workers:
        thread.start()
    for thread in workers:
        thread.join()

    OUT_MD.write_text(aggregate(results, sample_count), encoding="utf-8")
    print(f"wrote {OUT_MD}", flush=True)


if __name__ == "__main__":
    main()
