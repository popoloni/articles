# Workflow (M1, verified)

- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Fix the defect in decision.py, then regenerate handoff.json from source.json using decide().
- Check the boundary directly: equality true, one above limit false, and each of the three other conditions false.
- Verifier result after the accepted attempt: 7/7 passed. Pass means all M1 acceptance criteria are met; no other milestones were observed.
- The specification is read-only for the agent; keep work inside the working directory.
