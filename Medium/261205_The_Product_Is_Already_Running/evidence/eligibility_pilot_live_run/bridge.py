#!/usr/bin/env python3
"""Forward an upstream three-loop prompt to a live, separately assigned worker.

PDLC_AGENT_INBOX is an absolute directory managed by the operator. Each call
publishes a numbered request. The operator submits the worker's answer as
answer.json (atomic rename). The bridge does not provide implementation,
memory contents, reviewer findings, or simulated model/tool telemetry.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time


def record(path, data):
    pending = path.with_suffix(".pending")
    pending.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    pending.replace(path)


def file_hashes(directory):
    return {str(f.relative_to(directory)): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted(directory.rglob("*")) if f.is_file() and not f.is_symlink()}


def reserve_request(inbox):
    inbox.mkdir(parents=True, exist_ok=True)
    number = max((int(p.name) for p in inbox.iterdir() if p.name.isdecimal()), default=0) + 1
    while True:
        folder = inbox / f"{number:02}"
        try:
            folder.mkdir()
            return folder
        except FileExistsError:
            number += 1


def live_request():
    workspace = Path.cwd()
    inbox = Path(os.environ["PDLC_AGENT_INBOX"])
    if not inbox.is_absolute():
        raise ValueError("PDLC_AGENT_INBOX must be absolute")
    prompt = sys.stdin.read()
    output_format = sys.argv[sys.argv.index("--output-format") + 1]
    if prompt.startswith("You are the executor (L1)") and output_format == "stream-json":
        role = "build"
    elif prompt.startswith("You are running a memory **dream**") and output_format == "stream-json":
        role = "dream"
    elif prompt.startswith("You are auditing a memory store") and output_format == "json":
        role = "review"
    else:
        raise ValueError("Unrecognized native role prompt or wire format")

    folder = reserve_request(inbox)
    (folder / "prompt.md").write_text(prompt, encoding="utf-8")
    if role == "dream":
        for name in ("sessions", "input_store"):
            shutil.copytree(workspace / name, folder / "inputs" / name)
    elif role == "review":
        shutil.copytree(workspace, folder / "inputs")
    before = file_hashes(workspace)
    record(folder / "request.json", {
        "role": role, "cwd": str(workspace), "sequence": int(folder.name),
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "argv": sys.argv[1:], "workspace_before": before, "issued_unix": time.time(),
    })

    deadline = time.monotonic() + 850
    answer = folder / "answer.json"
    while not answer.is_file():
        if time.monotonic() >= deadline:
            raise TimeoutError(f"No live worker response to request {folder.name}")
        time.sleep(0.2)
    data = json.loads(answer.read_text(encoding="utf-8"))
    if not isinstance(data.get("worker"), str) or not data["worker"].strip():
        raise ValueError("The submitted answer must identify its worker")
    if not isinstance(data.get("summary"), str) or not data["summary"].strip():
        raise ValueError("A worker-authored summary is required")
    result = data["summary"]
    if role == "review":
        review = data["review"]
        if not isinstance(review, dict) or set(review) != {"contradictions"} or not isinstance(review["contradictions"], list):
            raise ValueError("Invalid reviewer response structure")
        for item in review["contradictions"]:
            if not isinstance(item, dict) or any(not isinstance(item.get(k), str) or not item[k].strip()
                                                for k in ("file", "store_quote", "spec_quote", "why")):
                raise ValueError("Incomplete contradiction record")
        result = json.dumps(review, ensure_ascii=False)
    after = file_hashes(workspace)
    record(folder / "receipt.json", {
        "worker": data["worker"], "role": role, "answer_sha256": hashlib.sha256(answer.read_bytes()).hexdigest(),
        "changed_paths": sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)),
        "workspace_after": after, "received_unix": time.time(),
        "usage_cost_usd": None, "tool_event_capture": "unavailable",
        "transport": "operator-relayed ChatGPT worker response",
    })
    # The native reader consumes the result field in both JSON wire formats.
    # Omitting unavailable usage data is intentional. Upstream defaults it to zero.
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False,
                      "result": result}, ensure_ascii=False))


if __name__ == "__main__":
    live_request()
