# What would count as success?

The primary engineering observation compares two candidates on the same SQLite file history and acceptance contract. Both must meet the v2 rule on new records. If the known faulty candidate also passes the preservation probe, the test has failed to discriminate. If the repaired candidate changes an old decision or cannot issue a legitimate new decision, the proposed repair fails.

The experiment uses score 65, between v1's inclusive cutoff of 60 and v2's inclusive cutoff of 70. Establish a real v1 receipt, retry it in a new process under v2, then read its stored row and submit a new request at the same score. Repeat the same workload independently on a copy for each candidate.

Compare a feature-only check, conventional CI running the identical full contract suite, and the native three-loop controller. Allow conventional CI to tie on discrimination. Its acceptance result and native L2 acceptance are engineering decisions. Candidate, role, destination and service decisions belong to a separate product-side policy exercise.

A useful release must be able to pass. Missing evidence, failed tests, a mismatched approval or self-approval must hold. The data-use exercise must record whether the check ran and whether a local write occurred. Hold retirement while the legacy client still relies on the service or observation is incomplete. Hold expansion if fewer than eight of ten simulated pilot users understand their result. These are declared exercise policies and scripted observations.

Learning succeeds mechanically only if the injected contradiction is detected, a native filtered store is created, and the next milestone prompt contains the good line and omits the bad one. No productivity or cost claim follows from injecting these responses.

## Which parts of the article did the case exercise?

These are the decision identifiers in the PDLC article. The three-loop controller supplies the engineering workflow inside that lifecycle. The evidence locations below are relative to `observed/validation/` unless stated otherwise.

| Article decision | What the case supplies | What a real team would still have to establish |
|---|---|---|
| G0 · Admit the work | The fictional pilot has a product owner, a proposed policy change and a stated user outcome. See the article and `input/SPEC.md`. | Actual customer need, cost of inaction and mandate to proceed. |
| G1 · Establish the baseline | A greenfield seed becomes an accepted first implementation. It issues a receipt into a real SQLite file. The brownfield experiment uses that file as its starting evidence. See `upgrade_replay.json`. | The deployed estate, other data stores, downstream consumers and obligations omitted from this small example. |
| G2 · Agree the change | The specification and six acceptance criteria define which decisions change, which remain durable, and how clients coexist. | Sign-off from accountable functions, legal applicability and recovery arrangements for a specific service. |
| G3 · Authorize execution | The charter defines the intended scope. A separate data-destination exercise records a permitted write, a blocked write and an abstention. See `product_decisions.json`. | Authenticated identities and enforcement on the actual tools, systems and network. |
| G4 · Accept the evidence | Native verification rejects the altered receipt, accepts the repair and reruns the full contract. Engineering results are associated with exact source digests. See `results.json` and `controller/final_verify.json`. | Adequate coverage and independence for the real change, including additional risks of the target environment. |
| G5 · Authorize release | A local version switch uses the verified candidate only after a matching pilot approval. The two holds and the successful switch appear in `pilot_activation.json`. | Real identities, protected approvals and deployment infrastructure. |
| G6 · Check actual operation | The selected code serves one retry and one new request against the same database. A separate expansion rule is tested with three invented customer cohorts. | Direct measures of customer comprehension, service quality and unintended effects over time. |
| G7 · Retire old state | Three synthetic usage histories exercise the retirement decision, including an old client still calling and a day with missing telemetry. See `product_decisions.json`. | Verified consumer migration, retention duties, access revocation and the actual removal of the old endpoint. |

### How the Knowledge Atlas shaped the experiment

The article drew on three specific links in the Atlas's reviewed chapters. ESA chapter 8 links to the Deterministic Failure Harness practice (PAT:014), which suggested planting a candidate that should fail. Chapter 9 links to Evidence-Pack Provenance (PAT:082), which suggested presenting a correct build with the wrong approval. Chapter 10 links to Regression Safety Net (PAT:015), which suggested opening the old database with the new code. These editorial relationships guided the design. The recorded program outputs supply the observations. [Reviewed chapter relationships at the article's Atlas revision](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/catalogues/reviewed-chapters.json)
