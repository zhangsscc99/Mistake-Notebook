#!/usr/bin/env python3
"""Generate replacement questions for items removed by the quality filter."""

from __future__ import annotations

import json
import random
import sys
import threading
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_wave4_llm as base  # noqa: E402
import apply_quality as aq  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
FINAL = SEED / "final"
TARGETS = {"地理": 522, "历史": 295, "英语": 501, "生物": 494, "化学": 530, "数学": 193, "语文": 684, "物理": 80}
BATCH = 3
WORKERS = 2
BATCH_SIZE = {category: BATCH for category in TARGETS}
MAX_TOKENS = 4500
base.SUBJECT_AREAS.setdefault("语文", ["现代文阅读","文言文","古诗词鉴赏","语言运用","修辞手法","默写","病句"])
base.SUBJECT_AREAS.setdefault("数学", ["函数","数列","三角函数","立体几何","解析几何","概率统计","导数","不等式"])


def load_seed() -> tuple[set[str], set[str]]:
    items = json.loads((FINAL / "dataset-reviewed.json").read_text(encoding="utf-8"))
    contents = {base.norm(item["content"]) for item in items}
    queries = {base.norm(item["query"]) for item in items}
    return contents, queries


def build_prompt(category: str, size: int, areas: list[str]) -> str:
    extra = ""
    if category == "英语":
        extra = (
            "- 如果是单项选择/完形填空，必须把 A/B/C/D 选项完整写进 content；"
            "如果是语法填空，在题干中明确写出括号提示词；answer 必须是字符串，不要输出数组\n"
        )
    if category in {"历史", "地理"}:
        extra = (
            "- 题干要有明确的时间、地点或区域；答案必须符合高中教材，不能编造史实/数据\n"
        )
    return (
        f"你是高中{category}老师，正在为一个错题本检索评测集出 {size} 道高质量题目。\n"
        f"本次重点覆盖：{'、'.join(areas)}；难度混合，difficulty 只能写 EASY/MEDIUM/HARD。\n"
        "硬性要求：\n"
        "- 题干完整、自洽、可独立作答，情境具体；不要把答案写进题干\n"
        "- 答案必须正确；analysis 说明思路和易错点，至少 20 字\n"
        "- 不要出现“题干：”“答案：”前缀，不要出现“取 g=10、空气阻力与转动惯量均忽略不计”这类与题目无关的套话\n"
        "- tags 给 2-4 个具体知识点，不要只写学科名\n"
        "- query 是学生口语搜题问法，15-45 字，必须针对该题的具体情境，不能照抄题干，不能与其他题重复\n"
        "- 避免重复这些常见模板：实验室配制/稀释溶液、恒温恒容容器、小球斜面、滑块碰撞、电阻串联；同一知识点最多出 2 题，每题换不同生活/实验情境\n"
        + extra
        + "- 只输出 JSON 数组，每项字段：difficulty, tags(字符串数组), content, answer, analysis, query；不要 markdown\n"
    )


def main() -> None:
    base.MODEL = "qwen-plus"
    contents, queries = load_seed()
    lock = threading.Lock()
    state = {}
    for category in TARGETS:
        path = FINAL / f"replacement-{category}.json"
        items = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        for item in items:
            contents.add(base.norm(item["content"]))
            queries.add(base.norm(item["query"]))
        state[category] = {"items": items, "path": path, "lock": threading.Lock()}

    def worker(category: str) -> None:
        st = state[category]
        need = TARGETS[category]
        areas = base.SUBJECT_AREAS.get(category) or [category]
        attempts = 0
        stall = 0
        while True:
            with st["lock"]:
                current = len(st["items"])
                if current >= need:
                    return
                size = min(BATCH, need - current)
            attempts += 1
            if attempts > need * 6:
                print(f"[{category}] attempt cap", flush=True)
                return
            mixed = random.sample(areas, min(4, len(areas)))
            try:
                text = base.chat(build_prompt(category, size, mixed), 0.8, MAX_TOKENS)
                batch = base.extract_json(text)
                if not isinstance(batch, list):
                    raise ValueError("not a list")
            except Exception as exc:  # noqa: BLE001
                print(f"[{category}] failed: {exc}", flush=True)
                time.sleep(8)
                continue
            accepted = []
            reasons = Counter()
            with lock:
                for raw in batch:
                    item = base.validate_item(raw, category, contents, queries, reasons)
                    if not item:
                        continue
                    if len(item["tags"]) < 2 or str(item["answer"]).strip().startswith("["):
                        continue
                    if aq.hard_reject(item):
                        continue
                    contents.add(base.norm(item["content"]))
                    queries.add(base.norm(item["query"]))
                    accepted.append(item)
            if accepted:
                with st["lock"]:
                    st["items"].extend(accepted)
                    st["path"].write_text(
                        json.dumps(
                            [
                                {
                                    "key": f"w4r-{category}-{i:04d}",
                                    "category": category,
                                    "categoryId": base.CATEGORY_ID[category],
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
            print(f"[{category}] +{len(accepted)} {total}/{need} batch={len(batch)} reasons={dict(reasons)}", flush=True)
            if stall >= 8:
                print(f"[{category}] stalled", flush=True)
                return

    threads = []
    for category in TARGETS:
        for _ in range(WORKERS):
            thread = threading.Thread(target=worker, args=(category,))
            thread.start()
            threads.append(thread)
    for thread in threads:
        thread.join()
    for category in TARGETS:
        print(category, len(state[category]["items"]), "/", TARGETS[category])


if __name__ == "__main__":
    main()
