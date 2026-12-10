#!/usr/bin/env python3
"""Run the replacement audit with quota cooldowns and restarts."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/Users/yanqinluo/Desktop/Mistake-Notebook")
AUDIT = ROOT / "backend/scripts/audit_correctness.py"
AUDIT_LOG = ROOT / "backend/scripts/audit.log"
WATCH_LOG = ROOT / "backend/scripts/audit-watchdog.log"
DETAILS = ROOT / "backend/src/main/resources/rag-seed/final/audit.jsonl"
REPL = ROOT / "backend/src/main/resources/rag-seed/final"
STALL = 60


def count_done() -> int:
    if not DETAILS.exists():
        return 0
    keys = set()
    for line in DETAILS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except Exception:
            continue
        if str(row.get("key", "")).startswith("w4r-"):
            keys.add(row["key"])
    return len(keys)


def target() -> int:
    keys = set()
    for path in REPL.glob("replacement-*.json"):
        try:
            for item in json.loads(path.read_text(encoding="utf-8")):
                keys.add(item["key"])
        except Exception:
            pass
    return len(keys)


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with WATCH_LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def main() -> None:
    total = target()
    log(f"target={total}")
    deadline = time.time() + 4 * 3600
    env = os.environ.copy()
    env["AUDIT_MODEL"] = "qwen-flash"
    while time.time() < deadline:
        done = count_done()
        log(f"progress {done}/{total}")
        if done >= total:
            log("audit complete")
            return
        proc = subprocess.Popen(
            [sys.executable, str(AUDIT), "--workers", "4"],
            cwd=str(ROOT),
            env=env,
            stdout=AUDIT_LOG.open("a", encoding="utf-8"),
            stderr=subprocess.STDOUT,
        )
        last = done
        last_change = time.time()
        while proc.poll() is None:
            time.sleep(15)
            current = count_done()
            if current > last:
                last = current
                last_change = time.time()
                continue
            if time.time() - last_change > STALL:
                log(f"stalled at {current}; cooling down")
                proc.kill()
                proc.wait()
                break
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        if count_done() >= total:
            log("audit complete")
            return
        time.sleep(30)
    log("watchdog deadline reached")


if __name__ == "__main__":
    main()
