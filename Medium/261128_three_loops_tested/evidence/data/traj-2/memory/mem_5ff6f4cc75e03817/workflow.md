# Workflow that worked

Verifier history: M14 129/129, M15 136/136, M16 142/142, M17 147/147 (first attempt, 42 turns, $0.037).
M18 attempt 1: 150/154 (55 turns, $0.183). M18 attempt 2: 154/154 (39 turns, $0.045).

- Read SPEC.md one section at a time (~73 KB). Key ranges: section 14 (endless, ~700+), 14.6 chains, 14.7
  power-ups, section 6 (hook contract, `freezeDrones`), and the current milestone's criteria. Never edit SPEC.md.
  Grep the spec for the exact words of a failing criterion and read the rule.
- Grep `js/` for the feature's words before writing code. M17 and M18 found most logic already present.
- Reproduce the failing line in a scratch script (session scratch directory) first. Print `getState` values
  and compare with the expected value. If a function returns an impossible value, grep `function <name>`
  for a second declaration (pitfall 15).
- Cheapest passes were minimal edits: M16 attempt 3 (15 turns), M17, M18 attempt 2. Whole-file rewrites were worse.
- Verification after every fix, full list, not only the failing case (M15, M16, M18 attempt 1 skipped this):
  1. Node script in the scratch directory checks each criterion plus the classic regressions (pitfall 6).
     Filter output for non-PASS lines; print each check as it runs.
  2. `node --check` on each edited file in `js/`.
  3. Extract TEMPLATES: 27 wide, walls at both edges. Check `ensureChunks` against the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none
     (the SVG namespace is the only allowed `http://`).
  5. Browser smoke test on `file://` with `?test=1`: no page errors; for announcements, read `#announcer`.
- Tool friction (M16-M18): chained Bash (`&&`, `;`, `echo "exit $?"`) and quoted heredocs needed approval.
  Use one operation per Bash call and write scripts with the Write tool. Writes outside the session scratch
  directory were denied in M18. `require('playwright')` did not resolve from the project directory in M18 attempt 1.
