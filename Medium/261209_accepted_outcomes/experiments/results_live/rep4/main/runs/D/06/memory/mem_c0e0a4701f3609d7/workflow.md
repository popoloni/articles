# Workflow (verified practice only)

- Derive outputs from source files rather than editing them by hand. Verified in attempt 02 (verifier 7/7): the handoff was regenerated from the source.
- Check each acceptance criterion at its boundary values before finishing. The verifier's `M1.boundary` check failed in attempt 01 for an inclusive-limit bug, so equality cases matter.
- Pass/fail is decided by the independent verifier. An agent's self-check is unconfirmed until the verifier reports.
