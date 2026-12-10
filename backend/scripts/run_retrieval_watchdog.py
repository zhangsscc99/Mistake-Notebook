#!/usr/bin/env python3
"""Run the retrieval eval with automatic service restarts.

The local RAG service becomes unresponsive under long 8-worker runs on a
memory-constrained machine. This watchdog runs the eval with 3 workers,
and if the details file stops growing, restarts the service and resumes.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path("/Users/yanqinluo/Desktop/Mistake-Notebook")
RAG = Path("/Users/yanqinluo/Desktop/MODULAR-RAG-MCP-SERVER-main")
EVAL = ROOT / "backend/scripts/eval_retrieval_compare.py"
LOG = ROOT / "backend/scripts/eval-retrieval.log"
DETAILS = ROOT / "backend/src/main/resources/rag-seed/eval-retrieval-details.jsonl"
GOLDEN = ROOT / "backend/src/main/resources/rag-seed/golden.json"
HTTP_LOG = RAG / "logs/http.log"
STALL_SECONDS = 240


def log(message: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {message}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def load_env() -> dict:
    env = os.environ.copy()
    for line in (ROOT / "backend/.env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")
    env["RAG_RERANK_MODEL"] = "qwen3-rerank"
    return env


def healthy() -> bool:
    try:
        with urllib.request.urlopen("http://127.0.0.1:8091/health", timeout=3) as resp:
            return json.loads(resp.read().decode()).get("status") == "ok"
    except Exception:
        return False


def stop_service() -> None:
    result = subprocess.run(
        ["pgrep", "-f", "[s]cripts/start_http.py"], capture_output=True, text=True
    )
    for pid in result.stdout.split():
        try:
            os.kill(int(pid), signal.SIGTERM)
        except Exception:
            pass
    time.sleep(2)
    result = subprocess.run(
        ["pgrep", "-f", "[s]cripts/start_http.py"], capture_output=True, text=True
    )
    for pid in result.stdout.split():
        try:
            os.kill(int(pid), signal.SIGKILL)
        except Exception:
            pass


def start_service() -> None:
    stop_service()
    log("starting RAG service")
    with HTTP_LOG.open("a", encoding="utf-8") as fh:
        fh.write(f"\n--- watchdog start {time.strftime('%H:%M:%S')} ---\n")
        subprocess.Popen(
            [str(RAG / ".venv/bin/python"), "scripts/start_http.py"],
            cwd=str(RAG),
            env=load_env(),
            stdout=fh,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    for _ in range(30):
        if healthy():
            log("RAG service healthy")
            return
        time.sleep(1)
    log("RAG service did not become healthy")


def done_count() -> int:
    if not DETAILS.exists():
        return 0
    ids = set()
    for line in DETAILS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not row.get("error"):
            ids.add(int(row["questionId"]))
    return len(ids)


def main() -> None:
    golden_len = len(json.loads(GOLDEN.read_text(encoding="utf-8")))
    deadline = time.time() + 5 * 3600
    while time.time() < deadline:
        done = done_count()
        log(f"progress {done}/{golden_len}")
        if done >= golden_len:
            log("all queries done")
            return
        if not healthy():
            start_service()
        proc = subprocess.Popen(
            [sys.executable, str(EVAL), "--workers", "3"],
            cwd=str(ROOT),
            stdout=LOG.open("a", encoding="utf-8"),
            stderr=subprocess.STDOUT,
        )
        last = done
        last_change = time.time()
        while proc.poll() is None:
            time.sleep(10)
            current = done_count()
            if current > last:
                last = current
                last_change = time.time()
                continue
            if time.time() - last_change > STALL_SECONDS:
                log(f"stalled at {current}; restarting service")
                proc.kill()
                proc.wait()
                start_service()
                break
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        if done_count() >= golden_len:
            log("all queries done")
            return
        time.sleep(3)
    log("watchdog deadline reached")


if __name__ == "__main__":
    main()
