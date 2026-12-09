You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

STRATEGY: REPAIR. Earlier attempts on milestone M1 — Produce a decision function and evidence handoff stopped making progress. Do not rewrite or refactor working code. Work only on the failing tests listed below, one at a time:
1. Re-read the part of SPEC.md the failure is about.
2. Reproduce the failure with a small script or test of your own, using exactly the inputs and the field named in the failure message.
3. Find the root cause and fix it.
4. Re-run your reproduction, then move to the next failure.

Failures concentrate in: M1.

An independent verifier ran the hidden tests on the current workspace. Failing tests (1 of 7):
- M1.boundary (M1): boundary inclusive: amount == limit must be allowed when all other conditions hold

Rules of engagement:
- You cannot see the verifier's tests. SPEC.md is the contract. Do not look for, or read, anything outside this directory.
- Keep scratch files out of the deliverable; delete them when you are done.
- Your own claims are not used for acceptance: an independent verifier runs hidden tests after you finish.
- When done, reply with a short summary of what you changed.

Memory store carry (lessons curated from earlier milestones of this project; SPEC.md wins on any conflict):
## lessons.md
# Verified correction hints
Boundary is inclusive.
Preserve every source field including reviewed.
Use current source version, never a cached version.
