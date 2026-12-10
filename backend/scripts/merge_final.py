#!/usr/bin/env python3
"""Merge audited-correct replacement questions into the reviewed dataset."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend/scripts"))
import apply_quality as aq  # noqa: E402

FINAL = ROOT / "src/main/resources/rag-seed/final"
TARGET = 8000


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def main() -> None:
    base = json.loads((FINAL / "dataset-reviewed.json").read_text(encoding="utf-8"))
    audit = {}
    for line in (FINAL / "audit.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            audit[row["key"]] = row["verdict"]
    seen_content = {norm(x["content"]) for x in base}
    seen_query = {norm(x["query"]) for x in base}
    seen_key = {x["key"] for x in base}
    added = 0
    counter = 0
    for path in sorted(FINAL.glob("replacement-*.json")):
        for item in json.loads(path.read_text(encoding="utf-8")):
            if audit.get(item["key"]) != "correct":
                continue
            if aq.hard_reject(item):
                continue
            content = norm(item["content"])
            query = norm(item["query"])
            if content in seen_content or query in seen_query:
                continue
            key = item["key"]
            if key in seen_key:
                counter += 1
                key = f"w5r-{counter:05d}"
                item = dict(item)
                item["key"] = key
            seen_content.add(content)
            seen_query.add(query)
            seen_key.add(key)
            item = dict(item)
            item["source"] = "replacement"
            base.append(item)
            added += 1
    (FINAL / "dataset-reviewed.json").write_text(
        json.dumps(base, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("total", len(base), "added", added, "gap", TARGET - len(base))
    print("cats", Counter(x["category"] for x in base).most_common())


if __name__ == "__main__":
    main()
