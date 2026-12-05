#!/usr/bin/env python3
"""Audit the bundled live run, rerun the engineering suite and replay a genuine upgrade."""
from __future__ import annotations

from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "run"
sys.path.insert(0, str(ROOT / "upstream"))
from threeloop import config, memory, prompts, verify
from threeloop.util import Audit, DEFAULT_IGNORE, digest

COMMIT = "0ec39793ebc6708b84cb9eafad2da16ce7195e87"
MANIFEST_SHA256 = "35a30d3511d27fbbda95a7a2326a21594cf12b4240b723a5b467647a2c25adeb"
IDS = {
    "M1": {
        "test_m1_receipts.TestFirstRelease.test_ac_1_1_v1_threshold_and_shape",
        "test_m1_receipts.TestFirstRelease.test_ac_1_2_retry_survives_restart",
        "test_m1_receipts.TestFirstRelease.test_ac_1_3_reused_id_with_changed_score",
    },
    "M2": {
        "test_m2_evolution.TestPolicyEvolution.test_ac_2_1_fresh_v2_thresholds",
        "test_m2_evolution.TestPolicyEvolution.test_ac_2_2_historic_v1_replay_under_v2",
        "test_m2_evolution.TestPolicyEvolution.test_ac_2_3_compatible_clients_and_conflict",
    },
}


def require(value, label):
    if not value:
        raise ValueError(label)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def hashes(folder):
    return {str(p.relative_to(folder)): checksum(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def check_pin():
    source = ROOT / "UPSTREAM.json"
    require(checksum(source) == MANIFEST_SHA256, "Upstream manifest changed")
    manifest = read(source)
    files = manifest["source_files_verified_against_git_blob_sha1"]
    require(manifest["commit"] == COMMIT and len(files) == 17, "Unexpected upstream revision")
    for name, expected in files.items():
        data = (ROOT / "upstream" / name.removeprefix("3-loop/")).read_bytes()
        require(sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == expected, name)
    return {"commit": COMMIT, "git_blobs_matched": len(files)}


def check_suite(result, expected):
    rows = result["results"]
    require(Counter(row["id"] for row in rows) == Counter(expected), "Unexpected engineering test inventory")
    require(all(row["pass"] is True and row["status"] == "pass" for row in rows), "Failed engineering check")
    require(result["summary"]["unmapped"] == 0, "Unmapped engineering test")
    return sorted(expected)


def folder_sequence():
    folders = sorted((p for p in (ROOT / "inbox").iterdir() if p.is_dir() and p.name.isdecimal()), key=lambda p: int(p.name))
    require([int(f.name) for f in folders] == list(range(1,len(folders)+1)), "Non-contiguous handoff records")
    return iter(folders)


def read_handoff(folders, expected_role):
    folder = next(folders)
    request, answer, receipt = (read(folder / name) for name in ("request.json", "answer.json", "receipt.json"))
    require(request["role"] == receipt["role"] == expected_role and request["sequence"] == int(folder.name),
            f"Role/sequence mismatch in {folder.name}")
    require(checksum(folder / "prompt.md") == request["prompt_sha256"], "Prompt digest mismatch")
    require(checksum(folder / "answer.json") == receipt["answer_sha256"]
            and receipt["worker"] == answer["worker"] and answer["summary"].strip(), "Worker response mismatch")
    before, after = request["workspace_before"], receipt["workspace_after"]
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    require(changed == receipt["changed_paths"], "Changed-path report inconsistent")
    require(receipt["usage_cost_usd"] is None and receipt["tool_event_capture"] == "unavailable",
            "Unexpected usage/telemetry metadata")
    return folder, answer, receipt


def check_dream(folders, entry, previous, cfg, scratch):
    folder, answer, receipt = read_handoff(folders, "dream")
    dream_dir = RUN / "dreams" / entry["dream"]
    record = read(dream_dir / "dream.json")
    ws = dream_dir / "ws"
    raw = RUN / "memory" / entry["store_in"]
    adopted = RUN / "memory" / entry["store_used"]
    require((folder / "prompt.md").read_bytes() == (dream_dir / "brief.md").read_bytes(), "Dream prompt mismatch")
    require(read(dream_dir / "transcript.jsonl")["result"] == answer["summary"], "Dream result mismatch")
    require(record["status"] == entry["status"] == "completed" and record["input_store"] == previous
            and record["output_store"] == entry["store_in"], "Dream progression mismatch")
    require(entry["review_passed"] and entry["store_used"], "Store not adopted")
    for name in ("sessions", "input_store"):
        require(hashes(ws/name) == hashes(folder/"inputs"/name), "Original dream inputs changed")
    if previous:
        require(hashes(ws/"input_store") == hashes(RUN/"memory"/previous), "Wrong previous store")
    require(hashes(ws) == receipt["workspace_after"] and all(p.startswith("output_store/") for p in receipt["changed_paths"]),
            "Dream workspace/receipt mismatch")
    require(memory.store_hash(raw) == record["output_sha"] == memory.store_hash(ws/"output_store"), "Dream hash mismatch")

    review_folder, review_answer, review_receipt = read_handoff(folders, "review")
    inputs = review_folder / "inputs"
    require(not review_receipt["changed_paths"] and hashes(inputs) == review_receipt["workspace_after"], "Review inputs changed")
    require(checksum(inputs/"SPEC.md") == checksum(cfg.spec) and hashes(inputs/"store") == hashes(raw), "Wrong review inputs")
    require((review_folder/"prompt.md").read_text() == prompts.SPEC_CHECK.format(context=cfg["context"]), "Unexpected review prompt")
    findings = review_answer["review"]["contradictions"]
    require(isinstance(findings,list) and len(findings) == entry["check_flags"], "Spec-check count mismatch")
    if findings:
        rebuilt = scratch / (entry["milestone"] + "-filtered")
        removed = memory.filter_store(raw, rebuilt, findings)
        require(hashes(rebuilt) == hashes(adopted) and read(adopted.with_suffix(".check.json")) ==
                {"contradictions": findings, **removed}, "Filtered store mismatch")
    else:
        require(raw == adopted, "Unexpected filtered store")
    return {"milestone":entry["milestone"], "curator":answer["worker"], "reviewer":review_answer["worker"],
            "source_store":entry["store_in"], "adopted_store":adopted.name, "adopted_store_hash":memory.store_hash(adopted),
            "flags":len(findings), "review_workspace_unchanged":True}


def check_records(cfg, scratch):
    result = read(RUN/"summary.json")
    require(result["status"] == "completed" and list(result["milestones"]) == ["M1","M2"], "Incomplete run")
    require(read(RUN/"state.json")["frozen"] == cfg.frozen(), "Frozen inputs changed")
    require([row["milestone"] for row in result["memory"]] == ["M1","M2"], "Incomplete learning history")
    chains = {}
    for trace in (RUN/"governance.jsonl", RUN/"episodes/M1/trace.jsonl", RUN/"episodes/M2/trace.jsonl"):
        require(trace.stat().st_size, "Missing audit chain")
        chains[str(trace.relative_to(ROOT))] = Audit(trace).head
    finished = json.loads((RUN/"governance.jsonl").read_text().splitlines()[-1])
    require(finished["event"] == "run_finished" and finished["data"]["summary_sha"] == digest(result), "Unbound summary")
    folders = folder_sequence()
    builds, dreams, attempts, accepted = [], [], {}, {}
    previous = None
    full_ids = IDS["M1"] | IDS["M2"]
    for entry in result["memory"]:
        m = entry["milestone"]
        episode_dir = RUN/"episodes"/m
        ep = read(episode_dir/"episode.json")
        milestone = result["milestones"][m]
        count = milestone["attempts"]
        require(milestone["status"] == ep["status"] == "accepted" and ep["attempts"] == len(ep["history"]) == count,
                f"Incomplete milestone {m}")
        require(milestone["memory_store"] == previous == ep["memory_store"], "Wrong input store")
        for n, attempt in enumerate(ep["history"], start=1):
            a = episode_dir/f"attempt_{n:02}"
            folder, answer, receipt = read_handoff(folders, "build")
            prompt = (a/"prompt.md").read_text()
            require(prompt == (folder/"prompt.md").read_text() and attempt["attempt"] == n, "Builder prompt/attempt mismatch")
            require(read(a/"transcript.jsonl")["result"] == answer["summary"], "Worker summary missing from native transcript")
            require(digest(read(a/"verify.json")) == attempt["evidence_sha"], "Changed engineering evidence")
            require(set(receipt["changed_paths"]) <= {"service.py"}, "Builder changed a path outside its declared deliverable")
            if (a/"snapshot").exists():
                native_files = {k:v for k,v in receipt["workspace_after"].items() if not set(Path(k).parts) & set(DEFAULT_IGNORE)}
                require(hashes(a/"snapshot") == native_files, "Build snapshot does not match handoff")
            if previous:
                d = RUN/"memory"/previous
                content = "\n\n".join(f"## {p.relative_to(d)}\n{p.read_text().strip()}" for p in sorted(d.rglob("*.md")))
                require(bool(content) and prompt.endswith(prompts.MEMORY.format(store=previous,text=content)), "Missing complete adopted memory")
            builds.append({"milestone":m,"attempt":n,"worker":answer["worker"],"changed_paths":receipt["changed_paths"]})
        accepted[m] = a/"snapshot"
        check_suite(read(a/"verify.json"), IDS["M1"] if m == "M1" else full_ids)
        attempts[m] = count
        dreams.append(check_dream(folders, entry, previous, cfg, scratch))
        previous = entry["store_used"]
    require(next(folders,None) is None, "Unexpected extra handoff")
    require(hashes(accepted["M2"]) == hashes(RUN/"product"), "Published snapshot differs from accepted build")
    final = read(RUN/"final_verify.json")
    check_suite(final, full_ids)
    require(final["summary"] == result["final_verification"], "Final verification summary mismatch")
    rerun = verify.run(cfg, RUN/"product", ["M1","M2"], scratch/"fresh"/"verify.json")
    passed = check_suite(rerun,full_ids)
    return {"attempts":attempts,"builders":builds,"learning":dreams,"m1_store_in_all_m2_prompts":True,
            "handoff_counts":{"build": len(builds), "dream": len(dreams), "review": len(dreams)},
            "captured_handoffs":len(builds)+2*len(dreams),"native_chain_heads":chains,
            "fresh_passing_test_ids":passed}, accepted


def replay(accepted, scratch):
    db = scratch/"prior.sqlite"
    caller = ("import json,sys; from service import submit; "
              "print(json.dumps(submit(sys.argv[1],sys.argv[2],64,sys.argv[3])))")
    def submit(m, request, policy):
        p = subprocess.run([sys.executable,"-B","-c",caller,str(db),request,policy],
                           cwd=accepted[m],capture_output=True,text=True,check=True)
        return json.loads(p.stdout)
    def rows():
        with sqlite3.connect(db) as conn:
            return [list(r) for r in conn.execute("SELECT request_id,score,decision,policy_version FROM receipts ORDER BY request_id")]
    old = submit("M1","PRIOR-81","v1")
    before = rows()
    retry = submit("M2","PRIOR-81","v2")
    after = rows()
    new = submit("M2","FRESH-82","v2")
    final = rows()
    original = {"request_id":"PRIOR-81","decision":"ACCEPT","policy_version":"v1"}
    fresh = {"request_id":"FRESH-82","decision":"REFER","policy_version":"v2"}
    require(old == retry == original and before == after == [["PRIOR-81",64,"ACCEPT","v1"]], "Historical decision changed")
    require(new == fresh and final == [["FRESH-82",64,"REFER","v2"], *before], "Fresh decision or final ledger wrong")
    return {"score":64,"initial":old,"retry":retry,"fresh":new,"unchanged_rows_on_retry":before,"final_rows":final,
            "versions_sha256":{m:checksum(d/"service.py") for m,d in accepted.items()}}


def main():
    pinned = check_pin()
    cfg = config.load(ROOT/"project"/"threeloop.json")
    with TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        evidence, accepted = check_records(cfg,scratch)
        upgrade = replay(accepted,scratch)
    report = {"status":"passed","upstream":pinned,**evidence,"upgrade_replay":upgrade,
              "unmeasured":["model billing","tokens","worker tool telemetry","learning's causal effect"]}
    (ROOT/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"PASS: {evidence['captured_handoffs']} live-worker handoffs, two adopted memory stores, "
          f"{len(evidence['fresh_passing_test_ids'])} fresh passing tests, preserved historical receipt.")


if __name__ == "__main__":
    main()
