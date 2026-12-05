"""Hidden variants of eligibility.py used to judge a generated regression suite. Never shown to an agent.

Each variant is a list of (old, new) replacements applied to workspace/eligibility.py.
  reference   both known defects fixed (the approved behaviour)
  fix_K1      only K1 fixed;  fix_K2  only K2 fixed
  uncertain   U1 changed (cents rounded instead of truncated); not a regression of any obligation
  m_*         a regression of one obligation that a useful suite must detect
"""
FIX_K1 = [("if not income < income_threshold", "if not income <= income_threshold")]
FIX_K2 = [(' and f != "income"]', "]"), ('income = int(request.get("income") or 0)', 'income = int(request["income"])')]
VARIANTS = {
    "reference": FIX_K1 + FIX_K2,
    "fix_K1": FIX_K1,
    "fix_K2": FIX_K2,
    "uncertain": [('income = int(request.get("income") or 0)', 'income = round(request.get("income") or 0)')],
    # obligation regressions (mutants)
    "m_P2_boundary": [('if request["age"] < 18', 'if request["age"] <= 18')],
    "m_P2_reason": [('decision["reasons"].append("AGE")', 'pass')],
    "m_P3_extra": [("EXTRA_PER_PERSON = 6000", "EXTRA_PER_PERSON = 5000")],
    "m_P3_two": [("THRESHOLDS = {1: 20000, 2: 27000}", "THRESHOLDS = {1: 20000, 2: 26000}")],
    "m_P4_order": [('decision["status"] = "ineligible" if', 'decision["reasons"].reverse()\n        decision["status"] = "ineligible" if')],
    "m_P1_order": [('return [f for f in REQUIRED if request.get(f) in (None, "") and f != "income"]',
                    'return sorted(f for f in REQUIRED if request.get(f) in (None, "") and f != "income")')],
    "m_P1_status": [('decision["status"] = "incomplete"', 'decision["status"] = "ineligible"')],
    "m_P5_recompute": [("    if rid in store.decisions:\n        return dict(store.decisions[rid])\n", "")],
    "m_P5_history": [("    if rid in store.decisions:\n        return dict(store.decisions[rid])\n",
                      "    if rid in store.decisions:\n        store.history.append({\"seq\": len(store.history) + 1, \"request_id\": rid, \"status\": store.decisions[rid][\"status\"]})\n        return dict(store.decisions[rid])\n")],
    "m_P6_audit": [("        store.history.append(", "        (lambda *a: None)(")],
    "m_P7_anyone": [('if reader.get("role") == "caseworker" or', 'if True or')],
    "m_P7_applicant": [('reader.get("id") == decision["applicant_id"]', 'reader.get("id") == decision["request_id"]')],
}
MUTANTS = [k for k in VARIANTS if k.startswith("m_")]


def build(source: str, name: str) -> str:
    out = source
    for old, new in VARIANTS[name]:
        if old not in out:
            raise ValueError(f"{name}: pattern not found: {old!r}")
        out = out.replace(old, new, 1)
    return out
