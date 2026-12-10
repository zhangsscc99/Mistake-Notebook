#!/usr/bin/env python3
"""Finalize the reviewed dataset to exactly TARGET items.

Base (curated/archive/new) items are always kept first. The remaining slots
are filled from quality-passed replacement items, allocated per category in
proportion to how many usable replacements each category has, so trimming
never wipes out a whole subject (e.g. keeping every 化学 replacement and no
语文 replacement just because of file order).

    python3 finalize_dataset.py            # write dataset-final.json
    python3 finalize_dataset.py --dry-run  # only print stats
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "src/main/resources/rag-seed/final"
TARGET = 8000
CATEGORY_ORDER = ["语文", "数学", "英语", "物理", "化学", "生物", "历史", "地理"]


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def allocate(available: dict[str, int], slots: int) -> dict[str, int]:
    """Largest-remainder allocation of `slots` proportional to availability."""
    total = sum(available.values())
    if total <= 0 or slots <= 0:
        return {key: 0 for key in available}
    quotas = {key: slots * value / total for key, value in available.items()}
    result = {key: min(int(quota), available[key]) for key, quota in quotas.items()}
    left = slots - sum(result.values())
    while left > 0:
        # Give the next slot to the category furthest below its ideal share.
        candidates = [key for key in available if result[key] < available[key]]
        if not candidates:
            break
        key = max(candidates, key=lambda k: quotas[k] - result[k])
        result[key] += 1
        left -= 1
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--target", type=int, default=TARGET)
    args = parser.parse_args()
    target = args.target

    items = json.loads((FINAL / "dataset-reviewed.json").read_text(encoding="utf-8"))
    seen_content: set[str] = set()
    seen_query: set[str] = set()
    base, repl = [], []
    for item in items:
        content = norm(item["content"])[:60]
        query = norm(item["query"])
        if content in seen_content or query in seen_query:
            continue
        seen_content.add(content)
        seen_query.add(query)
        if item.get("source") == "replacement":
            repl.append(item)
        else:
            base.append(item)

    base_by_cat = Counter(item["category"] for item in base)
    repl_by_cat = Counter(item["category"] for item in repl)
    slots = max(0, target - len(base))
    plan = allocate(dict(repl_by_cat), slots)

    repl_by_cat_items: dict[str, list[dict]] = defaultdict(list)
    for item in repl:
        repl_by_cat_items[item["category"]].append(item)
    for rows in repl_by_cat_items.values():
        rows.sort(key=lambda item: item["key"])

    picked_repl: list[dict] = []
    for category in CATEGORY_ORDER:
        picked_repl.extend(repl_by_cat_items.get(category, [])[: plan.get(category, 0)])
    final = base + picked_repl
    final.sort(key=lambda item: (CATEGORY_ORDER.index(item["category"]), item.get("source") != "replacement", item["key"]))

    stats = {
        "target": target,
        "reviewed_unique": len(items),
        "base_kept": len(base),
        "replacement_available": len(repl),
        "replacement_used": len(picked_repl),
        "final": len(final),
        "by_category": Counter(item["category"] for item in final).most_common(),
        "base_by_category": base_by_cat.most_common(),
        "replacement_used_by_category": Counter(item["category"] for item in picked_repl).most_common(),
        "by_source": Counter(item.get("source") for item in final).most_common(),
        "duplicates": {
            "content": len(final) - len({norm(item["content"])[:60] for item in final}),
            "query": len(final) - len({norm(item["query"]) for item in final}),
        },
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if args.dry_run:
        return
    (FINAL / "dataset-final.json").write_text(
        json.dumps(final, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (FINAL / "final-stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
