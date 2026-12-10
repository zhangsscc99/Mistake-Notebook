#!/usr/bin/env python3
"""Merge subagent audit verdicts + qwen audit fallback into the dataset."""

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
    verdicts = {}
    for path in (FINAL / "audit.jsonl",):
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    verdicts[row["key"]] = row["verdict"]
    agent_count = 0
    for path in sorted(FINAL.glob("agent-audit-*.json")):
        try:
            rows = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for row in rows:
            key = str(row.get("key") or "")
            if key:
                verdicts[key] = str(row.get("verdict") or "uncertain").lower()
                agent_count += 1

    base = json.loads((FINAL / "dataset-reviewed.json").read_text(encoding="utf-8"))
    seen_content = {norm(x["content"]) for x in base}
    seen_query = {norm(x["query"]) for x in base}
    seen_key = {x["key"] for x in base}
    added = 0
    counter = 0
    skipped = Counter()
    for path in sorted(FINAL.glob("replacement-*.json")):
        for item in json.loads(path.read_text(encoding="utf-8")):
            verdict = verdicts.get(item["key"])
            if verdict in {"wrong", "uncertain"}:
                skipped[f"verdict_{verdict}"] += 1
                continue
            if aq.hard_reject(item):
                skipped["hard_reject"] += 1
                continue
            content = norm(item["content"])
            query = norm(item["query"])
            if content in seen_content or query in seen_query:
                skipped["duplicate"] += 1
                continue
            item = dict(item)
            if item["key"] in seen_key:
                counter += 1
                item["key"] = f"w5r-{counter:05d}"
            seen_content.add(content)
            seen_query.add(query)
            seen_key.add(item["key"])
            item["source"] = "replacement"
            base.append(item)
            added += 1
    (FINAL / "dataset-reviewed.json").write_text(
        json.dumps(base, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("agent_verdicts", agent_count, "added", added, "total", len(base), "gap", TARGET - len(base))
    print("skipped", skipped.most_common())
    print("cats", Counter(x["category"] for x in base).most_common())


if __name__ == "__main__":
    main()
