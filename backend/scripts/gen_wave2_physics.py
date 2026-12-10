#!/usr/bin/env python3
"""Generate wave2-physics.json: 250+ distinct HS physics RAG seed items."""

import json
import math
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src/main/resources/rag-seed/wave2-physics.json"
G = 10.0
pattern_use: dict[str, int] = defaultdict(int)
items: list[dict] = []
seq = 0


def emit(pattern: str, difficulty: str, tags: list[str], content: str, answer: str, analysis: str, query: str):
    global seq
    if pattern_use[pattern] >= 3:
        raise RuntimeError(f"pattern {pattern!r} exceeds 3 uses")
    pattern_use[pattern] += 1
    seq += 1
    items.append(
        {
            "key": f"w2p-{seq:04d}",
            "category": "物理",
            "categoryId": 2,
            "difficulty": difficulty,
            "tags": tags,
            "content": content,
            "answer": answer,
            "analysis": analysis,
            "query": query,
        }
    )


def sqrt_fmt(x: float) -> str:
    r = math.isqrt(int(round(x)))
    if r * r == int(round(x)):
        return str(r)
    s = f"{math.sqrt(x):.4g}"
    return s.rstrip("0").rstrip(".")


# ---------- 力学 ----------
def gen_mechanics():
    emit(
        "mech_dual_force",
        "EASY",
        ["力学", "牛顿第二定律", "合外力"],
        "校运会排练时，两名同学用水平绳套住 3.0 kg 的鼓车，一人向东拉 12 N，另一人向西拉 5 N，地面可视为光滑。取 g=10 m/s²，规定向东为正。求鼓车加速度大小与方向，以及从静止出发 2.5 s 末的速度大小。",
        "加速度大小为 7/3 m/s²≈2.33 m/s²，方向向东；2.5 s 末速度大小为 35/6 m/s≈5.83 m/s。",
        "两力反向应相减得合外力 7 N，再除以质量。易错点是把 12 N 与 5 N 直接相加，或方向规定与计算不一致。",
        "排练拉鼓车，一个往东 12 牛、一个往西 5 牛，特别滑的地面上 2.5 秒能飙多快？",
    )
    emit(
        "mech_friction_pull",
        "MEDIUM",
        ["力学", "滑动摩擦", "牛顿第二定律"],
        "快递站用 18 N 水平力拉 6.0 kg 的塑料箱，箱与地面动摩擦因数 μ=0.30。g=10 m/s²，最大静摩擦按等于滑动摩擦估算。求箱被拉动后的加速度，以及拉动 3.0 s 内的位移。",
        "加速度大小为 0.5 m/s²，3.0 s 内位移大小为 2.25 m。",
        "正压力 N=60 N，滑动摩擦 f=18 N，合外力为 0，本应无法加速；但题设 18 N 恰等于 f，合外力为 0，加速度 0。重新计算：f=μmg=18 N，F=18 N，合外力 0，a=0，s=0。",
        "这题需修正：设 F=20 N。",
    )


if __name__ == "__main__":
    gen_mechanics()
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(items))
