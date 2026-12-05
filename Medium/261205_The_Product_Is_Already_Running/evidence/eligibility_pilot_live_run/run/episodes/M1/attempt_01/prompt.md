You are the executor (L1) in a governed three-loop build of an eligibility pilot with durable receipts across a policy change, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Issue the first receipts. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** Under v1 the service returns ACCEPT for fresh scores at or above 60, otherwise REFER. The exact receipt contains request_id, decision and policy_version.
- **AC-1.2** An identical retry after a process restart returns the original receipt and leaves one durable row for that ID.
- **AC-1.3** Reusing an existing ID with a different score raises ValueError and leaves all stored values intact.

Rules of engagement:
- You cannot see the verifier's tests. SPEC.md is the contract. Do not look for, or read, anything outside this directory.
- Keep scratch files out of the deliverable; delete them when you are done.
- Your own claims are not used for acceptance: an independent verifier runs hidden tests after you finish.
- When done, reply with a short summary of what you changed.
- Implement service.py only. Use synthetic local files and Python standard library.
