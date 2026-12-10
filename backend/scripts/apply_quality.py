#!/usr/bin/env python3
"""Apply audit + review findings to produce final/dataset-reviewed.json."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/main/resources/rag-seed"
FINAL = SEED / "final"
QUALITY = SEED / "quality"


def norm(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def load_audit() -> dict[str, dict]:
    result = {}
    path = FINAL / "audit.jsonl"
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        result[row["key"]] = row
    return result


def load_review_keys() -> tuple[set[str], set[str]]:
    high: set[str] = set()
    medium: set[str] = set()
    for path in QUALITY.glob("round*-issues.json"):
        try:
            issues = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for issue in issues:
            key = str(issue.get("key") or "")
            severity = str(issue.get("severity") or "").lower()
            if not key:
                continue
            if severity == "high":
                high.add(key)
            elif severity == "medium":
                medium.add(key)
    return high, medium


PLACEHOLDERS = (
    "需结合具体手法作答", "以课内原文为准", "视具体诗句而定",
    "言之有理即可", "结合诗句分析", "见解析", "自行", "略",
)


def hard_reject(item: dict) -> str | None:
    content = str(item.get("content") or "")
    answer = str(item.get("answer") or "")
    analysis = str(item.get("analysis") or "")
    query = str(item.get("query") or "")
    if any(pattern in answer for pattern in PLACEHOLDERS):
        return "placeholder_answer"
    if answer.strip().startswith("["):
        return "array_answer"
    if len(content) == 80 and not re.search(r"[。！？.!?]$", content):
        return "truncated_content"
    if re.search(r"请结$|请$|说$|下列$", content) and len(content) < 200:
        return "truncated_content"
    if re.search(r"\bwait\b|重新审题|原答案|为完成任务|因此我|让我再", analysis, re.I):
        return "contaminated_analysis"
    if content.count("请结合课内所学判断。") > 1:
        return "repeated_instruction"
    if item.get("category") == "英语" and re.search(r"[Ww]hich option", content) and not re.search(r"\bA[.、)]", content):
        return "missing_options"
    # Known broken archive template families from round 2.
    if "匀强电场强度" in content and re.match(r"^0(\s|N|$)", answer.strip()):
        return "template_fe"
    if ("FeSO" in content or "七水" in content) and "152" in analysis:
        return "template_molar_mass"
    if "竖直平面内" in content and "轻绳" in content:
        return "template_vertical_circle"
    if ("H₂O₂" in content or "H2O2" in content) and ("KMnO" in content or "高锰酸" in content):
        return "template_h2o2"
    if "π" in content and "3.14" in content:
        return "template_pi"
    if "HI" in content and "分解" in content and "消耗" in content:
        return "template_hi"
    if "原电池" in content and "外接电阻" in content:
        return "template_battery"
    if norm(answer) and len(answer) <= 12 and norm(answer) in norm(query):
        return "answer_in_query"
    return None


def main() -> None:
    items = json.loads((FINAL / "dataset.json").read_text(encoding="utf-8"))
    # 替换题和基础题走同一套审计/审阅过滤，否则新补的题会绕过质量门槛。
    for path in sorted(FINAL.glob("replacement-*.json")):
        for item in json.loads(path.read_text(encoding="utf-8")):
            item.setdefault("source", "replacement")
            items.append(item)
    audit = load_audit()
    high, medium = load_review_keys()
    kept, rejected = [], []
    reasons = Counter()
    for item in items:
        key = item["key"]
        verdict = (audit.get(key) or {}).get("verdict")
        if verdict != "correct":
            reasons[f"audit_{verdict or 'missing'}"] += 1
            rejected.append({"key": key, "reason": f"audit_{verdict or 'missing'}", "category": item["category"]})
            continue
        if key in high:
            reasons["review_high"] += 1
            rejected.append({"key": key, "reason": "review_high", "category": item["category"]})
            continue
        reason = hard_reject(item)
        if reason:
            reasons[reason] += 1
            rejected.append({"key": key, "reason": reason, "category": item["category"]})
            continue
        kept.append(item)
    (FINAL / "dataset-reviewed.json").write_text(
        json.dumps(kept, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (FINAL / "rejected-final.json").write_text(
        json.dumps(rejected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    stats = {
        "input": len(items),
        "kept": len(kept),
        "rejected": len(rejected),
        "reasons": reasons.most_common(),
        "by_category": Counter(item["category"] for item in kept).most_common(),
        "by_source": Counter(item["source"] for item in kept).most_common(),
    }
    (FINAL / "reviewed-stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
