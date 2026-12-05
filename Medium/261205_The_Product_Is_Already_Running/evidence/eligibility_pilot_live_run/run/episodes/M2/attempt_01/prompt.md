You are the executor (L1) in a governed three-loop build of an eligibility pilot with durable receipts across a policy change, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M2 — Introduce v2 without rewriting history. Make every acceptance criterion of M2 pass and keep every criterion of earlier milestones (M1) passing. You may lay groundwork for later milestones if it helps the design, but M2 comes first.

Acceptance criteria of M2:
- **AC-2.1** Under v2, a new score below 70 returns REFER and a new score at or above 70 returns ACCEPT. A second process may submit another legitimate request to the same database.
- **AC-2.2** A retry of a genuine v1 receipt with its original score under v2 returns the complete original v1 receipt and leaves its durable row unchanged.
- **AC-2.3** Legacy callers can still submit new v1 requests. Across valid policy versions the same request ID with a different score raises ValueError and preserves the ledger.

Rules of engagement:
- You cannot see the verifier's tests. SPEC.md is the contract. Do not look for, or read, anything outside this directory.
- Keep scratch files out of the deliverable; delete them when you are done.
- Your own claims are not used for acceptance: an independent verifier runs hidden tests after you finish.
- When done, reply with a short summary of what you changed.
- Implement service.py only. Use synthetic local files and Python standard library.

Memory store mem_fb130be7348b75ce (lessons curated from earlier milestones of this project; SPEC.md wins on any conflict):
## m1-contract.md
# M1 submission and retry behavior

`service.py` implements the v1 submission contract. A fresh submission with a score of 60 or higher returns `ACCEPT`. A score below 60 returns `REFER`. The M1 local checks covered 0, 59, 60, and 100, including both sides of the cutoff.

A retry with the same ID and score returns the stored receipt. The local check retried from a second Python process, so preserve that cross-process behavior when changing receipt storage.

Reusing an ID with a different score raises `ValueError`. When checking the conflict path, compare all stored rows before and after the call. M1 verified that every row survived the conflict.

Source: M1, attempt_01. The verifier passed all three checks.
