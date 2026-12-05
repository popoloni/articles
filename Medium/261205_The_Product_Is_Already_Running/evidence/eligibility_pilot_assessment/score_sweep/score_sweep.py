"""Replay both generated releases across the entire integer score domain, plus a known fault."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SCORES = range(101)
PAIRS = {
    "live_learning_on": ("learning_on_m1", "learning_on_m2"),
    "live_learning_off": ("learning_off_m1", "learning_off_m2"),
    "planted_negative_control": ("learning_on_m1", "planted_fault"),
}


def receipt(prefix, score, version):
    threshold = {"v1": 60, "v2": 70}[version]
    return {"request_id": f"{prefix}-{score:03d}",
            "decision": "ACCEPT" if score >= threshold else "REFER",
            "policy_version": version}


def execute_calls(module_file, database, prefix, version):
    """Child process. Import only this saved service and call its public interface."""
    spec = importlib.util.spec_from_file_location("candidate", module_file)
    candidate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(candidate)
    return [candidate.submit(str(database), f"{prefix}-{score:03d}", score, version)
            for score in SCORES]


def run_stage(module_file, db, prefix, version):
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "_stage",
               str(module_file), str(db), prefix, version]
    return json.loads(subprocess.check_output(command, text=True))


def ledger(db):
    with sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True) as connection:
        rows = connection.execute("SELECT request_id, score, decision, policy_version FROM receipts")
        return {key: {"request_id": key, "score": score, "decision": decision, "policy_version": version}
                for key, score, decision, version in rows}


def ranges(scores):
    result = []
    for score in scores:
        if result and result[-1][1] + 1 == score:
            result[-1][1] = score
        else:
            result.append([score, score])
    return result


def run_challenge():
    sources = HERE / "sources"
    manifest = json.loads((sources / "source_manifest.json").read_text())
    paths = {}
    for name, record in manifest.items():
        paths[name] = sources / record["file"]
        if hashlib.sha256(paths[name].read_bytes()).hexdigest() != record["sha256"]:
            raise RuntimeError(f"Archived implementation has changed: {name}")

    outcomes = []
    summary = {}
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        baseline = {}
        for pair, (first, second) in PAIRS.items():
            if first not in baseline:
                first_db = scratch / (first + ".sqlite")
                historical = run_stage(paths[first], first_db, "OLD", "v1")
                before = ledger(first_db)
                expected = [receipt("OLD", score, "v1") for score in SCORES]
                expected_rows = {r["request_id"]: dict(r, score=score) for score, r in enumerate(expected)}
                if historical != expected or before != expected_rows:
                    raise RuntimeError(f"First release did not establish a valid ledger: {first}")
                baseline[first] = first_db, historical, before
            first_db, historical, before = baseline[first]
            working = scratch / (pair + ".sqlite")
            shutil.copyfile(first_db, working)
            replayed = run_stage(paths[second], working, "OLD", "v2")
            after_retry = ledger(working)
            fresh = run_stage(paths[second], working, "NEW", "v2")
            final = ledger(working)
            copied_ids = set(before)
            expected_ids = copied_ids | {receipt("NEW", s, "v2")["request_id"] for s in SCORES}
            if set(after_retry) != copied_ids or set(final) != expected_ids:
                raise RuntimeError(f"Incorrect identity inventory in {pair}")

            rows = []
            for score in SCORES:
                original = historical[score]
                old_id = original["request_id"]
                new_expected = receipt("NEW", score, "v2")
                fresh_expected_row = dict(new_expected, score=score)
                original_row = before[old_id]
                row_after = after_retry[old_id]
                old_reply = replayed[score]
                returned_intact = old_reply == original
                stored_intact = original_row == row_after == final[old_id]
                decision_changed = old_reply["decision"] != original["decision"]
                rows.append({
                    "pair": pair, "score": score, "original_receipt": original,
                    "historical_retry": old_reply, "row_before": original_row,
                    "row_after_retry": row_after, "historical_row_final": final[old_id],
                    "fresh_receipt": fresh[score], "fresh_row_final": final[new_expected["request_id"]],
                    "returned_receipt_preserved": returned_intact,
                    "stored_historical_row_preserved": stored_intact,
                    "both_history_checks_pass": returned_intact and stored_intact,
                    "returned_decision_changed": decision_changed,
                    "only_policy_version_changed_in_return_and_row": (
                        original_row | {"policy_version": "v2"} == row_after == final[old_id]
                        and original | {"policy_version": "v2"} == old_reply),
                    "fresh_receipt_and_row_correct": (
                        new_expected == fresh[score] and fresh_expected_row == final[new_expected["request_id"]]),
                })
            outcomes.extend(rows)
            result = {"first_source": first, "upgrade_source": second, "n_scores": len(rows),
                      "first_release_correct": len(historical)}
            for key in ["fresh_receipt_and_row_correct", "returned_receipt_preserved",
                        "stored_historical_row_preserved", "both_history_checks_pass",
                        "returned_decision_changed", "only_policy_version_changed_in_return_and_row"]:
                successes = [v["score"] for v in rows if v[key]]
                result[key] = {"count": len(successes), "score_ranges_inclusive": ranges(successes)}
            summary[pair] = result
    report = {
        "method": "Post hoc finite-domain test of one specified sequential transition. "
                  "One initial request, one cross-policy retry and one fresh request for every "
                  "valid integer score. One interpreter per phase. All table columns and returned "
                  "receipt fields compared. The planted fault opens a copy of the live learning-on baseline.",
        "units": "Two generated upgrade pairs on the same task and one prepared negative control. "
                 "Scores are input coverage, not independent builds, projects or users.",
        "source_manifest": "sources/source_manifest.json", "arms": summary,
    }
    (HERE / "score_results.json").write_text(json.dumps(report, indent=2) + "\n")
    (HERE / "observations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in outcomes))
    for pair, arm in summary.items():
        print(pair, "fresh correct", arm["fresh_receipt_and_row_correct"]["count"],
              "old preserved", arm["both_history_checks_pass"]["count"],
              "decision changed", arm["returned_decision_changed"]["count"],
              "only policy version changed", arm["only_policy_version_changed_in_return_and_row"]["count"])


if __name__ == "__main__":
    if len(sys.argv) == 6 and sys.argv[1] == "_stage":
        print(json.dumps(execute_calls(*sys.argv[2:])))
    elif len(sys.argv) == 1:
        run_challenge()
    else:
        raise SystemExit("Usage: python3 -B score_sweep.py")
