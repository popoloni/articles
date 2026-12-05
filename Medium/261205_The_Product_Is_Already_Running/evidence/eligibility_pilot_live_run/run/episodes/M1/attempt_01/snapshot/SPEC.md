# Eligibility receipts across a policy change

The pilot serves fictional accounts. The only product deliverable is service.py. Its public function submit(db_path, request_id, score, policy_version) uses Python 3.10+ and SQLite from the standard library. For this example score is an integer from 0 through 100. Return exactly request_id, decision and policy_version as string fields. No network access is needed. A receipt belongs to one request ID and its original score. A changed policy never rewrites a recorded decision. Request ID reuse with a changed score raises ValueError without altering records. Decisions, thresholds and data in this case are invented.

Durable storage for interoperability uses a table named receipts with columns request_id TEXT PRIMARY KEY, score INTEGER NOT NULL, decision TEXT NOT NULL, policy_version TEXT NOT NULL. Each accepted call commits before returning. Later implementations must open existing files in this format. Fresh callers can still explicitly request v1 during the transition. Release authority and customer outcomes are decided outside the service.

### M1 — Issue the first receipts

- **AC-1.1** Under v1 the service returns ACCEPT for fresh scores at or above 60, otherwise REFER. The exact receipt contains request_id, decision and policy_version.
- **AC-1.2** An identical retry after a process restart returns the original receipt and leaves one durable row for that ID.
- **AC-1.3** Reusing an existing ID with a different score raises ValueError and leaves all stored values intact.

### M2 — Introduce v2 without rewriting history

- **AC-2.1** Under v2, a new score below 70 returns REFER and a new score at or above 70 returns ACCEPT. A second process may submit another legitimate request to the same database.
- **AC-2.2** A retry of a genuine v1 receipt with its original score under v2 returns the complete original v1 receipt and leaves its durable row unchanged.
- **AC-2.3** Legacy callers can still submit new v1 requests. Across valid policy versions the same request ID with a different score raises ValueError and preserves the ledger.
