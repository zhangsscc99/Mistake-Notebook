#!/usr/bin/env python3
"""把 archive 里的 8000 条原始题去重后，补齐到 8000 条唯一题。

用法：
  python3 gen_wave4_llm.py --build-archive
  python3 gen_wave4_llm.py --gen-queries
  python3 gen_wave4_llm.py --gen-new --pilot
  python3 gen_wave4_llm.py --gen-new

产物（都在 src/main/resources/rag-seed/）：
  wave4-archive.json      archive 去重后复用的题（带新 query）
  wave4-new-<科目>.json   新生成的题（带 query）
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import threading
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
ARCHIVE = SEED / "archive"
ENV_PATH = ROOT / ".env"

CATEGORY_ID = {
    "数学": 1,
    "物理": 2,
    "化学": 3,
    "英语": 4,
    "语文": 5,
    "生物": 6,
    "历史": 7,
    "地理": 8,
}

SUBJECT_AREAS = {
    "历史": [
        "先秦与秦汉", "隋唐制度", "宋元经济", "明清政治", "晚清变局",
        "辛亥革命与民国", "新中国成立后", "古代世界文明", "近代西方革命",
        "两次世界大战", "冷战与全球化", "史学方法与史料",
    ],
    "地理": [
        "地球运动", "大气环流与天气", "水循环与洋流", "地貌与地质作用",
        "人口与城镇化", "农业与工业区位", "交通与区域发展", "资源与环境",
        "区域地理（中国）", "区域地理（世界）", "地理信息技术", "人地协调",
    ],
    "英语": [
        "时态与语态", "非谓语动词", "定语从句", "名词性从句", "状语从句",
        "虚拟语气", "主谓一致", "词汇辨析", "完形填空", "阅读理解",
        "七选五", "语法填空",
    ],
    "生物": [
        "细胞结构与功能", "细胞代谢", "细胞增殖与分化", "遗传规律",
        "基因表达", "变异与育种", "神经调节", "体液调节", "免疫调节",
        "种群与群落", "生态系统", "生物技术与工程",
    ],
}

TARGETS = {"历史": 520, "英语": 470, "地理": 410, "生物": 320}
BATCH_SIZE = {"历史": 3, "英语": 3, "地理": 3, "生物": 3}
WORKERS_PER_CATEGORY = 2
MAX_TOKENS = 4000
CHECKPOINT = ROOT / "scripts" / ".wave4-checkpoint.jsonl"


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
MODEL = os.environ.get("WAVE4_MODEL") or "qwen-flash"


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_curated() -> list[dict]:
    items = []
    for path in sorted(SEED.glob("*.json")):
        if path.name == "golden.json" or path.name.startswith("wave4-"):
            continue
        batch = json.loads(path.read_text(encoding="utf-8"))
        items.extend(batch)
    return items


def load_archive() -> list[dict]:
    items = []
    for path in sorted(ARCHIVE.glob("batch-*.json")):
        items.extend(json.loads(path.read_text(encoding="utf-8")))
    return items


def build_archive() -> None:
    curated = load_curated()
    archive = load_archive()
    base_prefix = {norm(item["content"])[:40] for item in curated}
    seen = set(base_prefix)
    keep = []
    for item in archive:
        content = norm(item.get("content"))
        if not content:
            continue
        prefix = content[:40]
        if prefix in seen:
            continue
        seen.add(prefix)
        keep.append(
            {
                "key": f"w4a-{len(keep) + 1:04d}",
                "category": item["category"],
                "categoryId": CATEGORY_ID[item["category"]],
                "difficulty": item.get("difficulty") or "MEDIUM",
                "tags": item.get("tags") or [],
                "content": item["content"],
                "answer": item.get("answer") or "",
                "analysis": item.get("analysis") or "",
                "query": item.get("query") or "",
                "query2": "",
            }
        )
    out = SEED / "wave4-archive.json"
    out.write_text(json.dumps(keep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"curated={len(curated)} archive={len(archive)} keep={len(keep)} -> {out}")
    print(Counter(item["category"] for item in keep).most_common())


def chat(prompt: str, temperature: float, max_tokens: int, retries: int = 5) -> str:
    body = json.dumps(
        {
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        },
        ensure_ascii=False,
    ).encode()
    request = urllib.request.Request(
        BASE_URL + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + API_KEY},
    )
    delay = 5
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=360) as response:
                data = json.loads(response.read().decode())
            choice = data["choices"][0]
            if choice.get("finish_reason") == "length":
                raise ValueError("output truncated")
            return choice["message"]["content"]
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                print(f"HTTP {exc.code}, retry in {delay}s", flush=True)
                time.sleep(delay)
                delay = min(int(delay * 1.6) + 1, 45)
                continue
            raise
        except Exception as exc:  # noqa: BLE001
            if attempt < retries - 1:
                print(f"{type(exc).__name__}: {exc}; retry in {delay}s", flush=True)
                time.sleep(delay)
                delay = min(int(delay * 1.6) + 1, 45)
                continue
            raise
    raise RuntimeError("unreachable")


def extract_json(text: str):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start = text.find("[")
    end = text.rfind("]")
    if start < 0 or end < start:
        raise ValueError("no JSON array")
    raw = text[start : end + 1]
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        raw = re.sub(r",\s*([\]}])", r"\1", raw)
        return json.loads(raw)


def gen_queries() -> None:
    path = SEED / "wave4-archive.json"
    if not path.exists():
        raise SystemExit("先运行 --build-archive")
    items = load_json(path)
    curated = load_curated()
    used = {norm(item["query"]) for item in curated if item.get("query")}
    used |= {norm(item["query"]) for item in items if item.get("query")}

    by_cat: dict[str, list[dict]] = defaultdict(list)
    for item in items:
        if not item.get("query2"):
            by_cat[item["category"]].append(item)

    lock = threading.Lock()
    done = [0]

    def worker(category: str, pending: list[dict]) -> None:
        while pending:
            batch = pending[:20]
            pending = pending[20:]
            lines = []
            for i, item in enumerate(batch, 1):
                lines.append(f"{i}. {item['content'][:220]}")
            prompt = (
                f"下面是 {len(batch)} 道高中{category}题。请为每道题写一个学生用口语搜题时会用的问法。\n"
                "要求：针对该题的具体情境、关键数据或专有名词；15-50 个字；像学生真的会说的话；"
                "不要用“这题怎么做”“求解析”这类通用套话；任意两条不能相同。\n"
                "只输出 JSON 字符串数组，顺序与题目顺序一致，不要 markdown 代码块。\n\n"
                + "\n".join(lines)
            )
            try:
                text = chat(prompt, 0.7, 2500)
                queries = extract_json(text)
                if not isinstance(queries, list) or len(queries) != len(batch):
                    raise ValueError("count mismatch")
            except Exception as exc:  # noqa: BLE001
                print(f"[{category}] query batch failed: {exc}", flush=True)
                pending = batch + pending
                time.sleep(10)
                continue
            accepted = 0
            for item, query in zip(batch, queries):
                q = norm(str(query))
                if not (6 <= len(q) <= 80):
                    continue
                with lock:
                    if q in used:
                        continue
                    used.add(q)
                item["query2"] = str(query).strip()
                accepted += 1
            with lock:
                done[0] += accepted
            print(f"[{category}] queries +{accepted} total={done[0]}", flush=True)
            path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    threads = []
    for category, pending in by_cat.items():
        thread = threading.Thread(target=worker, args=(category, pending))
        thread.start()
        threads.append(thread)
    for thread in threads:
        thread.join()
    missing = sum(1 for item in items if not item.get("query2"))
    print(f"queries done={len(items) - missing}/{len(items)}")


def validate_item(
    raw: dict,
    category: str,
    contents: set[str],
    queries: set[str],
    reasons: Counter | None = None,
) -> dict | None:
    def reject(reason: str) -> None:
        if reasons is not None:
            reasons[reason] += 1
        return None

    if not isinstance(raw, dict):
        return reject("not_dict")
    content = str(raw.get("content") or "").strip()
    answer = str(raw.get("answer") or "").strip()
    analysis = str(raw.get("analysis") or "").strip()
    query = str(raw.get("query") or "").strip()
    difficulty = str(raw.get("difficulty") or "MEDIUM").upper()
    tags = raw.get("tags") or []
    content_limit = 1200 if category == "英语" else 800
    query_limit = 150 if category == "英语" else 110
    if not (30 <= len(content) <= content_limit):
        return reject("content_len")
    if not (1 <= len(answer) <= 500) or len(analysis) < 15:
        return reject("answer_analysis")
    if not (6 <= len(norm(query)) <= query_limit):
        return reject("query_len")
    if difficulty not in {"EASY", "MEDIUM", "HARD"}:
        difficulty = "MEDIUM"
    if not isinstance(tags, list) or not tags:
        return reject("tags")
    tags = [str(tag).strip() for tag in tags if str(tag).strip()][:4]
    if len(tags) < 1:
        return reject("tags")
    if norm(content) in contents:
        return reject("dup_content")
    if norm(query) in queries:
        return reject("dup_query")
    return {
        "difficulty": difficulty,
        "tags": tags,
        "content": content,
        "answer": answer,
        "analysis": analysis,
        "query": query,
    }


def gen_new(pilot: bool = False) -> None:
    curated = load_curated()
    archive_path = SEED / "wave4-archive.json"
    archive = load_json(archive_path) if archive_path.exists() else []
    contents = {norm(item["content"]) for item in curated + archive}
    queries = {norm(item["query"]) for item in curated + archive if item.get("query")}

    state: dict[str, dict] = {}
    for category in TARGETS:
        path = SEED / f"wave4-new-{category}.json"
        items = load_json(path) if path.exists() else []
        for item in items:
            contents.add(norm(item["content"]))
            queries.add(norm(item["query"]))
        state[category] = {"items": items, "path": path, "lock": threading.Lock()}

    targets = {
        category: (BATCH_SIZE[category] if pilot else need)
        for category, need in TARGETS.items()
    }
    global_lock = threading.Lock()

    def worker(category: str) -> None:
        st = state[category]
        need = targets[category]
        areas = SUBJECT_AREAS[category]
        attempts = 0
        stall = 0
        while True:
            with st["lock"]:
                current = len(st["items"])
                if current >= need:
                    break
                size = min(BATCH_SIZE[category], need - current)
            attempts += 1
            if attempts > need * 6:
                print(f"[{category}] attempt cap reached", flush=True)
                break
            mixed = random.sample(areas, min(3, len(areas)))
            prompt = (
                f"你是高中{category}老师，为一个错题本检索评测集出 {size} 道互不相同的{category}题。"
                f"本次重点覆盖：{'、'.join(mixed)}；难度混合（EASY/MEDIUM/HARD）。\n"
                "要求：\n"
                "- 题干完整、可独立作答，情境具体，不要套用同一个模板，不要把答案写进题干\n"
                "- 不要出现“题干：”“答案：”这类前缀\n"
                "- answer 简洁准确；analysis 说明思路和易错点\n"
                "- query 是学生口语搜题时会用的自然问法，必须针对该题的具体情境和数据，不能是通用套话，不能与其他题重复\n"
                "- 只输出 JSON 数组，每项字段：difficulty, tags(字符串数组), content, answer, analysis, query\n"
                "不要输出 markdown 代码块。"
            )
            try:
                text = chat(prompt, 0.9, MAX_TOKENS)
                batch = extract_json(text)
                if not isinstance(batch, list):
                    raise ValueError("not a list")
            except Exception as exc:  # noqa: BLE001
                print(f"[{category}] generation failed: {exc}", flush=True)
                time.sleep(8)
                continue
            accepted = []
            reasons: Counter = Counter()
            with global_lock:
                for raw in batch:
                    item = validate_item(raw, category, contents, queries, reasons)
                    if not item:
                        continue
                    contents.add(norm(item["content"]))
                    queries.add(norm(item["query"]))
                    accepted.append(item)
            if accepted:
                with st["lock"]:
                    st["items"].extend(accepted)
                    st["path"].write_text(
                        json.dumps(
                            [
                                {
                                    "key": f"w4-{category}-{i:04d}",
                                    "category": category,
                                    "categoryId": CATEGORY_ID[category],
                                    **item,
                                }
                                for i, item in enumerate(st["items"], 1)
                            ],
                            ensure_ascii=False,
                            indent=2,
                        )
                        + "\n",
                        encoding="utf-8",
                    )
                    total = len(st["items"])
                stall = 0
            else:
                with st["lock"]:
                    total = len(st["items"])
                stall += 1
            print(
                f"[{category}] +{len(accepted)} {total}/{need} "
                f"batch={len(batch)} reasons={dict(reasons)}",
                flush=True,
            )
            if stall >= 8:
                print(f"[{category}] stalled", flush=True)
                break
        print(f"[{category}] DONE {total}/{need}", flush=True)

    threads = []
    for category in targets:
        for _ in range(WORKERS_PER_CATEGORY):
            thread = threading.Thread(target=worker, args=(category,))
            thread.start()
            threads.append(thread)
    for thread in threads:
        thread.join()
    for category, need in targets.items():
        print(f"{category}: {len(state[category]['items'])}/{need}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-archive", action="store_true")
    parser.add_argument("--gen-queries", action="store_true")
    parser.add_argument("--gen-new", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.build_archive:
        build_archive()
    if args.gen_queries:
        gen_queries()
    if args.gen_new:
        gen_new(pilot=args.pilot)
