#!/usr/bin/env python3
"""Independent 40-item quality sample on the final dataset."""

from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, "backend/scripts")
import audit_correctness as a  # noqa: E402

a.MODEL = "qwen-flash"


def main() -> None:
    items = json.load(open("backend/src/main/resources/rag-seed/final/dataset-final.json", encoding="utf-8"))
    by = defaultdict(list)
    for x in items:
        by[x["category"]].append(x)
    rng = random.Random(20261104)
    sample = []
    for cat in sorted(by):
        sample += rng.sample(by[cat], 5)

    def run(x):
        return x, a.chat(a.prompt_for(x))

    results = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        for x, r in ex.map(run, sample):
            results.append({"key": x["key"], "category": x["category"], **r})
    out = "backend/src/main/resources/rag-seed/final/round6-sample.json"
    open(out, "w", encoding="utf-8").write(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print("sample", len(results), Counter(r["verdict"] for r in results).most_common())
    for r in results:
        if r["verdict"] != "correct":
            print(r["key"], r["category"], r["verdict"], "|", r["reason"][:100])


if __name__ == "__main__":
    main()
