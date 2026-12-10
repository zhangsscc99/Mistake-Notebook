#!/usr/bin/env python3
"""Merge reviewed dataset + replacement questions into exactly 8,000 items."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
FINAL = SEED / "final"
TARGET = 8000
CATEGORY_ID = {
    "数学": 1, "物理": 2, "化学": 3, "英语": 4,
    "语文": 5, "生物": 6, "历史": 7, "地理": 8,
}


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def main() -> None:
    base = json.loads((FINAL / "dataset-reviewed.json").read_text(encoding="utf-8"))
    seen_content = {norm(item["content"])[:60] for item in base}
    seen_query = {norm(item["query"]) for item in base}
    seen_key = {item["key"] for item in base}
    merged = list(base)
    replacements = []
    for path in sorted(FINAL.glob("replacement-*.json")):
        for item in json.loads(path.read_text(encoding="utf-8")):
            content = str(item.get("content") or "").strip()
            answer = str(item.get("answer") or "").strip()
            analysis = str(item.get("analysis") or "").strip()
            query = str(item.get("query") or "").strip()
            tags = [str(tag).strip() for tag in (item.get("tags") or []) if str(tag).strip()]
            if not content or not answer or not query or answer.startswith("["):
                continue
            if len(content) < 20 or len(content) > 1200 or len(analysis) < 10:
                continue
            if len(tags) < 2 or item.get("category") not in CATEGORY_ID:
                continue
            ckey = norm(content)
            qkey = norm(query)
            if ckey[:60] in seen_content or qkey in seen_query or item["key"] in seen_key:
                continue
            seen_content.add(ckey[:60])
            seen_query.add(qkey)
            seen_key.add(item["key"])
            replacements.append(
                {
                    "key": item["key"],
                    "source": "replacement",
                    "category": item["category"],
                    "categoryId": CATEGORY_ID[item["category"]],
                    "difficulty": str(item.get("difficulty") or "MEDIUM").upper(),
                    "tags": tags[:4],
                    "content": content,
                    "answer": answer,
                    "analysis": analysis,
                    "query": query,
                }
            )
    merged.extend(replacements)
    if len(merged) > TARGET:
        drop = len(merged) - TARGET
        merged = merged[:-drop] if drop < len(replacements) else merged[:TARGET]
    (FINAL / "dataset-final.json").write_text(
        json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    stats = {
        "base": len(base),
        "replacements_available": len(replacements),
        "final": len(merged),
        "by_source": Counter(item["source"] for item in merged).most_common(),
        "by_category": Counter(item["category"] for item in merged).most_common(),
    }
    (FINAL / "final-stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
