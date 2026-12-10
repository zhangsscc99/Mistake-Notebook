#!/usr/bin/env python3
"""Rule-based quality filter. Produces final/dataset.json + rejected.json."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
OUT = SEED / "final"
OUT.mkdir(exist_ok=True)

CATEGORY_ID = {
    "数学": 1, "物理": 2, "化学": 3, "英语": 4,
    "语文": 5, "生物": 6, "历史": 7, "地理": 8,
}

BOILERPLATE = [
    r"取\s*g\s*=\s*10\s*m/s²[，,]\s*空气阻力与转动惯量均忽略不计[，,]各量按题给数值计算。?",
    r"请结合题意与常见错因作答[，,]注意单位换算与有效数字[，,]避免只记结论不推过程。?",
    r"请按教材公式逐步计算[，,]结果化简到最简形式。注意单位与符号[，,]不要把近似值和精确根式混用。?",
    r"请按高中数学常规步骤计算[，,]写出最简结果[，,]注意符号、定义域与单位[，,]避免跳步和口算失误。?",
]


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def clean(text: str | None) -> str:
    value = str(text or "").strip()
    for pattern in BOILERPLATE:
        value = re.sub(pattern, "", value)
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def load_curated() -> list[dict]:
    files = [
        "chemistry.json", "math.json", "physics.json", "literacy.json", "diverse-bank.json",
    ]
    files += sorted(p.name for p in SEED.glob("wave2-*.json"))
    files += sorted(p.name for p in SEED.glob("wave3-*.json"))
    items = []
    for name in files:
        path = SEED / name
        if path.exists():
            items.extend(json.loads(path.read_text(encoding="utf-8")))
    return items


def main() -> None:
    sources = {
        "curated": load_curated(),
        "new": [],
        "archive": json.loads((SEED / "wave4-archive.json").read_text(encoding="utf-8")),
    }
    for path in sorted(SEED.glob("wave4-new-*.json")):
        sources["new"].extend(json.loads(path.read_text(encoding="utf-8")))

    kept: list[dict] = []
    rejected: list[dict] = []
    seen_content: set[str] = set()
    seen_prefix60: set[str] = set()
    seen_query: set[str] = set()
    seen_key: set[str] = set()
    reject_reasons = Counter()

    def reject(source: str, item: dict, reason: str) -> None:
        reject_reasons[reason] += 1
        rejected.append(
            {
                "source": source,
                "key": item.get("key"),
                "category": item.get("category"),
                "reason": reason,
                "content": str(item.get("content") or "")[:200],
            }
        )

    for source, items in sources.items():
        for item in items:
            key = str(item.get("key") or "")
            category = str(item.get("category") or "")
            content = clean(item.get("content"))
            answer = clean(item.get("answer"))
            analysis = clean(item.get("analysis"))
            query = clean(item.get("query2") or item.get("query"))

            if not key or key in seen_key:
                reject(source, item, "key")
                continue
            if category not in CATEGORY_ID:
                reject(source, item, "category")
                continue
            if "连线易错" in content or "综合易错" in content:
                reject(source, item, "error_correction")
                continue
            if "待补充" in content or "这题需修正" in content or "待补充" in answer:
                reject(source, item, "placeholder")
                continue
            if answer.strip().startswith("["):
                reject(source, item, "array_answer")
                continue
            if not (15 <= len(content) <= 1200):
                reject(source, item, "content_length")
                continue
            if not (1 <= len(answer) <= 600):
                reject(source, item, "answer_length")
                continue
            if len(analysis) < 8:
                reject(source, item, "analysis_length")
                continue
            if not (4 <= len(norm(query)) <= 150):
                reject(source, item, "query_length")
                continue

            content_key = norm(content)
            prefix = content_key[:60]
            query_key = norm(query)
            if content_key in seen_content or prefix in seen_prefix60:
                reject(source, item, "duplicate_content")
                continue
            if query_key in seen_query:
                reject(source, item, "duplicate_query")
                continue

            tags = [str(tag).strip() for tag in (item.get("tags") or []) if str(tag).strip()]
            tags = list(dict.fromkeys(tags))
            if category not in tags:
                tags.append(category)
            if len(tags) < 2:
                tags.append("综合")
            difficulty = str(item.get("difficulty") or "MEDIUM").upper()
            if difficulty not in {"EASY", "MEDIUM", "HARD"}:
                difficulty = "MEDIUM"

            seen_key.add(key)
            seen_content.add(content_key)
            seen_prefix60.add(prefix)
            seen_query.add(query_key)
            kept.append(
                {
                    "key": key,
                    "source": source,
                    "category": category,
                    "categoryId": CATEGORY_ID[category],
                    "difficulty": difficulty,
                    "tags": tags[:4],
                    "content": content,
                    "answer": answer,
                    "analysis": analysis,
                    "query": query,
                }
            )

    (OUT / "dataset.json").write_text(
        json.dumps(kept, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "rejected.json").write_text(
        json.dumps(rejected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    stats = {
        "total_in": sum(len(items) for items in sources.values()),
        "kept": len(kept),
        "rejected": len(rejected),
        "reasons": reject_reasons.most_common(),
        "by_source": Counter(item["source"] for item in kept).most_common(),
        "by_category": Counter(item["category"] for item in kept).most_common(),
    }
    (OUT / "stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
