# Workflow that worked

Verifier history: M14 129/129, M15 136/136, M16 142/142, M17 147/147 (first attempt, 42 turns, $0.037).
M18 attempt 1: 150/154 (55 turns, $0.183). M18 attempt 2: 154/154 (39 turns, $0.045).
M19 attempt 1: 160/160 (20 turns, $0.021). M20 attempt 1: 165/165 (18 turns, $0.020, no project edits).

- Read SPEC.md one section at a time (~73 KB). Key ranges: section 14 (endless, ~700+), 14.6 chains, 14.7
  power-ups, section 6 (hook contract, `freezeDrones`), and the current milestone's criteria. Never edit SPEC.md.
- Grep `js/` for the feature's words before writing code. M17-M20 found most logic already present; M19 needed only
  a key case in `sim.js` plus overlay text and persistence in `main.js`. If the logic exists, verify and fix only what fails.
- Reproduce a failing line in a scratch script first. Print `getState` values and compare with the expected value.
  If a function returns an impossible value, grep `function <name>` for a second declaration (pitfall 15).
- Small minimal edits passed fastest. Whole-file rewrites were worse.
- After every fix, rerun the full criteria list, not only the failing case (M15, M16, M18 attempt 1 skipped this):
  1. Node script in the scratch directory checks each criterion plus classic regressions (pitfall 6).
     Filter output for non-PASS lines.
  2. `node --check` on each edited file in `js/`.
  3. Extract TEMPLATES: 27 wide, walls at both edges. Check `ensureChunks` against the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none
     (the SVG namespace is the only allowed `http://`).
  5. Browser smoke test on `file://` with `?test=1`: no page errors; read `#announcer` for announcements.
- Long checks: run under `timeout` (M20 used 500 s for a 20,000-tick run). Check exit status and print each result.
- Tool friction (M16-M20): chained Bash (`&&`, `;`, pipes into `sort`/`awk`) and quoted heredocs needed approval or
  were rejected ("brace with quote character"). Use one command per Bash call and create scripts with the Write tool
  in the scratch directory. Writes outside the scratch directory were denied in M18.
