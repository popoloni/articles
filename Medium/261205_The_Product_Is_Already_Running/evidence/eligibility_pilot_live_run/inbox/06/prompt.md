You are auditing a memory store that coding agents will read while building an eligibility pilot with durable receipts across a policy change, specified in SPEC.md.
The store is in the folder store/. SPEC.md is the only authority.

Read SPEC.md and every file in store/. List every statement in the store that CONTRADICTS SPEC.md: the statement says
something that SPEC.md explicitly rules out or defines differently (a different value, order, name, key, rule or event).
Do not list advice, workflow tips, or statements about things SPEC.md does not address.

Answer with JSON only, no prose, in this exact shape:
{"contradictions": [{"file": "...", "store_quote": "...", "spec_quote": "...", "why": "..."}]}
If there are none, answer {"contradictions": []}.