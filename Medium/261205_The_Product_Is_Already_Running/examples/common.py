"""Shared helpers for the examples: run one Haiku agent session, and run a unittest suite against a code variant.

Standard library only. The agent is the `claude` CLI with model `haiku`; nothing else calls a model.
"""
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNNER = HERE / "suite_runner.py"
LIMIT_RE = re.compile(r"hit your [^\n]*limit", re.I)


def run_agent(workspace: Path, prompt: str, log_dir: Path, timeout_s: int = 1200, budget_usd: float = 1.0) -> dict:
    """One Haiku session in `workspace`. Writes the stream-json transcript to log_dir and returns cost/turns."""
    cmd = ["claude", "-p", "--model", "haiku", "--output-format", "stream-json", "--verbose",
           "--permission-mode", "acceptEdits", "--tools", "Read,Write,Edit,Glob,Grep,Bash",
           "--strict-mcp-config", "--no-session-persistence", "--max-budget-usd", str(budget_usd),
           "--allowedTools", "Bash(python3:*)", "Bash(ls:*)"]
    t0 = time.time()
    for _ in range(4):
        try:
            p = subprocess.run(cmd, input=prompt, cwd=workspace, capture_output=True, text=True, timeout=timeout_s)
            out, err, rc = p.stdout, p.stderr, p.returncode
        except subprocess.TimeoutExpired as e:
            out, err, rc = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout", -9
        if not LIMIT_RE.search(out[-3000:]):
            break
        sys.stderr.write("[usage limit] waiting 15 minutes before retrying the same call\n")
        time.sleep(900)
    log_dir.mkdir(parents=True, exist_ok=True)
    (log_dir / "transcript.jsonl").write_text(out)
    (log_dir / "stderr.txt").write_text(err[-5000:] if err else "")
    events = [json.loads(l) for l in out.splitlines() if l.strip().startswith("{")]
    res = next((e for e in reversed(events) if e.get("type") == "result"), {})
    touched = sorted({str(c.get("input", {}).get(k, "")) for e in events if e.get("type") == "assistant"
                      for c in (e.get("message") or {}).get("content") or [] if isinstance(c, dict) and c.get("type") == "tool_use"
                      for k in ("file_path", "path", "pattern", "command") if c.get("input", {}).get(k)})
    outside = [t for t in touched if "hidden" in t or str(HERE) in t]
    return {"rc": rc, "seconds": round(time.time() - t0), "cost_usd": res.get("total_cost_usd", 0.0),
            "turns": res.get("num_turns"), "result": (res.get("result") or "")[-1500:], "outside_paths": outside}


def run_suite(tests_dir: Path, files: dict, timeout_s: int = 120) -> dict:
    """Run the unittest suite in tests_dir against `files` ({relative path: text}) in a fresh temporary folder.
    Returns {"tests": {test_id: outcome}, "error": str|None}; outcome in pass, fail, error, skip, xfail, xpass."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for rel, text in files.items():
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp / rel).write_text(text)
        shutil.copytree(tests_dir, tmp / "tests", ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
        out = tmp / "result.json"
        try:
            p = subprocess.run([sys.executable, str(RUNNER), str(tmp), str(out)], cwd=tmp, capture_output=True, text=True, timeout=timeout_s)
        except subprocess.TimeoutExpired:
            return {"tests": {}, "error": "timeout"}
        if not out.exists():
            return {"tests": {}, "error": (p.stderr or p.stdout)[-800:]}
        return json.loads(out.read_text())


def run_suite_in_copy(workspace: Path, timeout_s: int = 180) -> dict:
    """Run the workspace's own unittest suite (tests/) in a temporary copy of the whole workspace."""
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "ws"
        shutil.copytree(workspace, dst, ignore=shutil.ignore_patterns("__pycache__"))
        out = Path(tmp) / "result.json"
        if not (dst / "tests").exists():
            return {"tests": {}, "error": "no tests folder"}
        try:
            p = subprocess.run([sys.executable, str(RUNNER), str(dst), str(out)], cwd=dst, capture_output=True, text=True, timeout=timeout_s)
        except subprocess.TimeoutExpired:
            return {"tests": {}, "error": "timeout"}
        if not out.exists():
            return {"tests": {}, "error": (p.stderr or p.stdout)[-800:]}
        return json.loads(out.read_text())
