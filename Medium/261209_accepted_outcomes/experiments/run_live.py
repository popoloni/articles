"""Live replication of the four-arm benchmark with Claude Haiku through the Claude Code CLI.

Same 24 tasks, fixtures, operational gates, oracle, cost-free attempt-1 draft and fail-closed wrapper as
run_benchmark.py. What changes is who repairs and who curates memory:

- Attempt 1 of every episode submits the same injected draft as the scripted benchmark (no model call), so each
  arm starts from identical defects.
- Every later attempt is a real `claude -p --model haiku` call made by the unmodified upstream ClaudeExecutor,
  with the controller's own prompt (spec criteria, gate feedback, memory store).
- In arms C and D every dream and every spec-consistency check is a real Haiku call made by the upstream
  memory module. Nothing is scripted or injected into memory.
- The oracle runs after each episode and its output never reaches a prompt or a memory store.

Mode `unprompted` is a separate probe: Haiku receives the inherited draft with the controller's build prompt and
no gate feedback, one attempt, base gate. It measures how many injected defects the agent removes on its own.

Costs are the API-equivalent USD that the CLI reports (`total_cost_usd`), summed from the upstream ledger.
"""
from __future__ import annotations

import argparse, csv, json, os, shutil, sys, time
from pathlib import Path

os.environ.pop("CLAUDECODE", None)  # allow a headless child CLI
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_benchmark as rb  # noqa: E402  (Config, ScriptedWorker, adopt_guard, oracle, audit_files, fixtures)
from threeloop import memory, spec  # noqa: E402
from threeloop.executor import ClaudeExecutor  # noqa: E402
from threeloop.progress import Run  # noqa: E402
from threeloop.util import read_json, write_json  # noqa: E402

MODEL = "haiku"
RULES = [
    "The authoritative source record for this task is source.json in this directory. Read it; never modify it.",
    "The deliverables are decision.py and handoff.json in this directory.",
    "You may run python3 for your own checks. Run one simple command per Bash call.",
]


class LiveConfig(rb.Config):
    def __init__(self, arm, source, seed):
        super().__init__(arm, source)
        self.seed = seed
        self["agent"] = {"command": "claude", "model": MODEL, "tools": "Read,Write,Edit,Glob,Grep,Bash",
                         "allowed_bash": ["Bash(python3:*)", "Bash(ls:*)", "Bash(cat:*)"], "permission_mode": "acceptEdits",
                         "per_call_budget_usd": 0.5, "per_call_timeout_s": 600, "rules": RULES}
        self["memory"].update(command="claude", model=MODEL, dream_budget_usd=0.5, check_budget_usd=0.2)
        self["budget"]["total_usd"] = 3.0


class SeededThenHaiku:
    """Attempt 1: the scripted benchmark's injected draft, unchanged. Attempts 2+: Claude Haiku."""
    name = "seeded-draft-then-claude-haiku"

    def __init__(self, profile, source, agent, protected):
        self.draft = rb.ScriptedWorker(profile, source)
        self.claude = ClaudeExecutor(agent, protected)
        self.n = 0

    def run(self, prompt, ws, out):
        self.n += 1
        if self.n == 1:
            self.draft.run("", ws, out)  # empty prompt: no feedback, no hints, so the draft keeps its injected defects
            return {"ok": True, "cost_usd": 0.0, "cost_known": True, "turns": 0, "duration_s": 0, "model": "seeded-draft",
                    "stop": "seeded", "summary": "injected draft submitted as attempt 1", "permission_denials": 0,
                    "tool_calls": {}, "boundary_flags": []}
        return self.claude.run(prompt, ws, out)


def make_seed(dest: Path, profile: str, source: Path, with_draft: bool) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    shutil.copy2(source, dest / "source.json")
    if with_draft:
        rb.ScriptedWorker(profile, source).run("", dest, dest)
    return dest


def ledger_split(r: Run) -> dict:
    rows = [json.loads(l) for l in r.ledger.read_text().splitlines()] if r.ledger.exists() else []
    att = sum(x["cost_usd"] for x in rows if "/attempt_" in x["item"])
    dream = sum(x["cost_usd"] for x in rows if x["item"].startswith("dream/"))
    check = sum(x["cost_usd"] for x in rows if x["item"].startswith("spec-check/"))
    unknown = sum(1 for x in rows if not x.get("cost_known", True))
    return dict(usd_attempts=round(att, 5), usd_dream=round(dream, 5), usd_check=round(check, 5),
                usd_total=round(att + dream + check, 5), cost_unknown=unknown)


def run_arm(arm: str, out: Path, cases, mode: str) -> list[dict]:
    rows, prev = [], None
    protected = [rb.FIX / "gate.py", rb.FIX / "oracle.py", rb.OUT / "inputs"]
    for wave, profile, source in cases:
        d = out / "runs" / arm / source.stem
        seed = make_seed(out / "seeds" / arm / source.stem, profile, source, with_draft=(mode == "unprompted"))
        gate_arm = "A" if mode == "unprompted" else arm
        cfg = LiveConfig(gate_arm, source, seed)
        if mode == "unprompted":
            cfg["budget"]["max_attempts_per_milestone"] = 1
            ex = ClaudeExecutor(cfg["agent"], protected)
        else:
            ex = SeededThenHaiku(profile, source, cfg["agent"], protected)
        r = Run(d, cfg, ex)
        store = None
        if prev is not None:
            shutil.copytree(prev, d / "memory" / "carry")
            store = "carry"
            r.gov.append("memory_carried", source_sha=rb.tree_hash(prev))
        t0 = time.time()
        report = r.episode(spec.load(cfg)[0], ["M1"], store)
        accepted = report["status"] == "accepted"
        o = rb.oracle(r, source)
        entry, quarantined, dream_status = {}, False, None
        if mode == "main" and accepted and arm in "CD":
            dream = memory.run_dream(r, [("M1", d / "episodes" / "M1" / f"attempt_{h['attempt']:02}") for h in report["history"]], store)
            dream_status = dream["status"]
            if dream["status"] == "completed":
                entry = memory.adopt(r, dream["output_store"], "after accepted M1")
                if arm == "D":
                    selected = rb.adopt_guard(r, entry, store)
                    quarantined = selected != entry.get("store_used")
                else:
                    selected = entry.get("store_used") or store
                if selected:
                    prev = d / "memory" / selected
        ex_rows = [read_json(d / "episodes" / "M1" / f"attempt_{h['attempt']:02}" / "executor.json") for h in report["history"]]
        live = [e for e in ex_rows if e.get("model") != "seeded-draft"]
        hist = report["history"]
        row = dict(mode=mode, arm=arm, wave=wave, profile=profile, case=source.stem, accepted=int(accepted),
                   correct=int(o["correct"]), accepted_correct=int(accepted and o["correct"]),
                   false_accept=int(accepted and not o["correct"]), attempts=report["attempts"],
                   haiku_attempts=len(live), escalated=int(not accepted), reason=report["reason"],
                   behavior_pass=o["behavior_pass"], retained=o["retained"], applicable=o["applicable"],
                   passed_after_attempt1=hist[0]["passed"] if hist else None, total_checks=report["total"],
                   dream=dream_status, check_flags=entry.get("check_flags"), memory_removed=entry.get("removed", 0),
                   memory_unmatched=entry.get("unmatched", 0), quarantined=int(quarantined),
                   executor_errors=sum(1 for e in live if not e.get("ok")),
                   boundary_flags=sum(len(e.get("boundary_flags") or []) for e in live),
                   models=";".join(sorted({e.get("model") or "" for e in live})),
                   wall_s=round(time.time() - t0, 1), audit_chains=rb.audit_files(d), **ledger_split(r))
        rows.append(row)
        print(json.dumps({k: row[k] for k in ("arm", "case", "profile", "accepted", "correct", "attempts", "usd_total")}), flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--rep", required=True)
    ap.add_argument("--mode", choices=["main", "unprompted"], default="main")
    ap.add_argument("--cases", default="", help="comma-separated case ids for a pilot")
    a = ap.parse_args()
    out = ROOT / "results_live" / f"rep{a.rep}" / a.mode
    cases = []
    for wave, profile in [(w, p) for w in range(1, 5) for p in rb.PROFILES]:
        ix = len(cases) + 1
        cases.append((wave, profile, rb.OUT / "inputs" / f"{ix:02}.json"))
    if a.cases:
        keep = set(a.cases.split(","))
        cases = [c for c in cases if c[2].stem in keep]
    (out / "runs" / a.arm).mkdir(parents=True, exist_ok=True)
    rows = run_arm(a.arm, out, cases, a.mode)
    f = out / f"episodes_{a.arm}.csv"
    with f.open("w", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote", f)


if __name__ == "__main__":
    main()
