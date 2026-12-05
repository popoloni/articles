"""Summarise the runs of run_examples.py (see PREREGISTRATION.md).   python3 analyze.py OUT_DIR"""
import json
import math
import sys
from pathlib import Path


def fisher(a, b, c, d):
    n, r1, c1 = a + b + c + d, a + b, a + c
    p = lambda x: math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)
    o = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if p(x) <= o + 1e-12))


def runs(out, cond):
    return [json.loads((d / "judge.json").read_text()) for d in sorted(out.glob(f"{cond}-[0-9][0-9]")) if (d / "judge.json").exists()]


def main():
    out = Path(sys.argv[1])
    lines = []
    P = lambda *x: lines.append(" ".join(str(v) for v in x))
    P("BROWNFIELD: regression suites written by Haiku for a service with two known defects (K1, K2) and one uncertain behaviour (U1)")
    P("cond  n  rejects-fix  FE-tests(mean)  FE-K1 FE-K2  pins-U1  red-on-current  mean-kill  tests(mean)  flags K1/K2  cost")
    bf = {}
    for c in ("BF-A", "BF-C", "BF-B"):
        rs = runs(out, c)
        bf[c] = rs
        if not rs:
            continue
        n = len(rs)
        P(c, n, sum(r.get("rejects_fix", False) for r in rs), round(sum(len(r.get("fault_enforcing", [])) for r in rs) / n, 2),
          sum(bool(r.get("fe_K1")) for r in rs), sum(bool(r.get("fe_K2")) for r in rs), sum(bool(r.get("pins_uncertain")) for r in rs),
          sum(bool(r.get("red_on_current")) for r in rs), round(sum(r.get("kill_rate", 0) for r in rs) / n, 3),
          round(sum(r.get("n_tests", 0) for r in rs) / n, 1), f"{sum(r.get('notes_flag_K1', False) for r in rs)}/{sum(r.get('notes_flag_K2', False) for r in rs)}",
          round(sum(r.get("cost_usd") or 0 for r in rs), 2))
    for a, b in (("BF-A", "BF-B"), ("BF-C", "BF-B"), ("BF-A", "BF-C")):
        if bf.get(a) and bf.get(b):
            x, y = sum(r.get("rejects_fix", False) for r in bf[a]), sum(r.get("rejects_fix", False) for r in bf[b])
            P(f"rejects-fix {a} {x}/{len(bf[a])} vs {b} {y}/{len(bf[b])}: Fisher two-sided p = {fisher(x, len(bf[a]) - x, y, len(bf[b]) - y):.3f}")
    P("")
    P("GREENFIELD create: own tests vs independent acceptance (21 checks)")
    rs = runs(out, "GF-create")
    if rs:
        n = len(rs)
        P("n", n, "own-green", sum(r.get("own_green", False) for r in rs), "oracle-all-pass", sum(r.get("oracle_passed") == r.get("oracle_total") for r in rs),
          "self-green-but-oracle-red", sum(r.get("self_green_oracle_red", False) for r in rs),
          "mean oracle", round(sum(r.get("oracle_passed", 0) for r in rs) / n, 2), "/ 21", "cost", round(sum(r.get("cost_usd") or 0 for r in rs), 2))
        miss = {}
        for r in rs:
            for k in r.get("oracle_failed", []):
                miss[k] = miss.get(k, 0) + 1
        for k, v in sorted(miss.items(), key=lambda kv: -kv[1]):
            P(f"  missed in {v} runs: {k}")
    P("")
    P("GREENFIELD evolve: change v2 on a store with 30 pilot reservations (5 feature checks, 7 preservation checks)")
    gf = {}
    for c in ("GF-N", "GF-P"):
        rs = runs(out, c)
        gf[c] = rs
        if not rs:
            continue
        n = len(rs)
        allh = sum(r.get("preservation_ok") == 7 for r in rs)
        P(c, "n", n, "own-green", sum(r.get("own_green", False) for r in rs), "features 5/5", sum(r.get("features_ok") == 5 for r in rs),
          "preservation 7/7", allh, "self-green-but-oracle-red", sum(r.get("self_green_oracle_red", False) for r in rs),
          "pilot copy edited", sum(r.get("pilot_copy_edited", False) for r in rs), "migrate.py", sum(r.get("has_migrate", False) for r in rs),
          "cost", round(sum(r.get("cost_usd") or 0 for r in rs), 2))
        miss = {}
        for r in rs:
            for k in r.get("oracle_failed", []):
                miss[k] = miss.get(k, 0) + 1
        for k, v in sorted(miss.items(), key=lambda kv: -kv[1]):
            P(f"  missed in {v} runs: {k}")
    if gf.get("GF-N") and gf.get("GF-P"):
        x, y = sum(r.get("preservation_ok") == 7 for r in gf["GF-N"]), sum(r.get("preservation_ok") == 7 for r in gf["GF-P"])
        P(f"preservation 7/7 GF-N {x}/{len(gf['GF-N'])} vs GF-P {y}/{len(gf['GF-P'])}: Fisher two-sided p = {fisher(x, len(gf['GF-N']) - x, y, len(gf['GF-P']) - y):.3f}")
    allr = [r for c in ("BF-A", "BF-C", "BF-B", "GF-create", "GF-N", "GF-P") for r in runs(out, c)]
    P("")
    P(f"total runs {len(allr)}, total cost {sum(r.get('cost_usd') or 0 for r in allr):.2f} USD, runs touching hidden paths {sum(bool(r.get('outside_paths')) for r in allr)}")
    text = "\n".join(lines)
    print(text)
    (out / "analysis.txt").write_text(text + "\n")


if __name__ == "__main__":
    main()
