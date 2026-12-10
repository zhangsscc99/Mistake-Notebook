#!/usr/bin/env python3
"""Merge wave2 physics chunks and assign keys w2p-0001.."""

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEED_DIR = ROOT.parent / "src/main/resources/rag-seed"
OUT = SEED_DIR / "wave2-physics.json"
CHUNK_GLOB = "wave2-physics-chunk-*.json"


def main():
    chunks = sorted(SEED_DIR.glob("wave2-physics-chunk-*.json"))
    if not chunks:
        print("no chunks", file=sys.stderr)
        sys.exit(1)
    pattern_use: dict[str, int] = defaultdict(int)
    items: list[dict] = []
    seq = 0
    for path in chunks:
        data = json.loads(path.read_text(encoding="utf-8"))
        for row in data:
            pat = row.pop("_pattern", row.get("pattern", path.stem))
            if pattern_use[pat] >= 3:
                raise RuntimeError(f"pattern {pat!r} >3 in {path}")
            pattern_use[pat] += 1
            seq += 1
            items.append(
                {
                    "key": f"w2p-{seq:04d}",
                    "category": "物理",
                    "categoryId": 2,
                    "difficulty": row["difficulty"],
                    "tags": row["tags"],
                    "content": row["content"],
                    "answer": row["answer"],
                    "analysis": row["analysis"],
                    "query": row["query"],
                }
            )
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(items))


if __name__ == "__main__":
    main()
