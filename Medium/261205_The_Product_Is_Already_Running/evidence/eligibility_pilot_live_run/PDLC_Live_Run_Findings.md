# Did the eligibility pilot run with live three-loop agents?

**4 December 2026 · Addendum to “Can a policy change rewrite yesterday’s decision?”**

Yes. After the earlier scripted fault rehearsal and the learning-disabled model build, we started a fresh run with the real three-loop controller and live model workers in both model-driven loops. We used the unmodified v2 controller from Enrico Papalini’s repository at commit `0ec39793ebc6708b84cb9eafad2da16ce7195e87`. The model workers were separate ChatGPT agent sessions. A local adapter and an operator relayed the controller’s prompts and workers’ responses. The native Claude Code executable was unavailable in this environment.

The project started with its original specification and seed and an empty memory store. The synthetic data, milestones and hidden engineering checks were the same as in the first experiment. The default executor path ran with learning and specification checking enabled. Only the provider command and its model label changed in the live charter.

## Who did what

- **L1, execution.** Separate agents implemented the initial service and its policy upgrade. Each received the controller's prompt and the current code. The agents were asked to stay inside their assigned workspace. The suite was kept outside it. There was no OS-level isolation between agent roles.
- **L2, progress.** The framework’s deterministic controller chose the milestone, ran the verifier, decided acceptance and scheduled learning. Both the code and the native milestone evidence are included.
- **L3, learning.** After each accepted milestone, a fresh agent read the supplied session evidence and wrote Markdown memory. Another fresh agent read the proposed memory and the specification. The framework performed its structural checks, processed the reviewer response, and adopted a store. The recorded session evidence available to curation contained the worker’s final summary and verification outcome. Raw tool events were unavailable.

| Completed milestone | Engineering attempts | Contradictions reported in proposed memory | Adopted memory files |
|---|---:|---:|---|
| M1 | 1 | 0 | m1-contract.md |
| M2 | 1 | 0 | m1-contract.md |

The first curator recorded the original cutoff, how a retry must return a saved receipt across processes, and how to verify that a conflicting request leaves the stored rows intact. The evidence audit compared the entire reviewed store with the text at the end of the upgrade builder’s actual prompt. They matched. The last store is available for future work. This two-milestone case ends before any subsequent agent would consume it.

## What happened to the product

The first milestone passed all three applicable checks. The upgrade passed all six cumulative checks. A fresh run of those six checks against the archived product passed. A second experiment wrote an original request with score 64 using the first implementation and reopened that same SQLite file with the new implementation. A retry returned the original `ACCEPT/v1` receipt and left the row intact. A new request at score 64 returned `REFER/v2`.

The case’s external pilot rules were also rerun on the two live-generated versions. A known defective implementation from the earlier rehearsal supplied the negative control. It failed exactly the historical-replay test. The local selector held that candidate, held the live upgrade when presented with approval for the wrong artifact and activated the live build when the approval matched. The active service then returned the original receipt for R17 and issued the new decision for R18. All 19 specified product-policy scenarios produced the expected decisions. Approvals, audience data and operating observations were fixtures. The database and changes to the local version selector were real.

## What this run adds to the article

This run verifies that the specified product transition worked with model-written code, live curation and independent model review, while the framework preserved the memory handoff. It observed one transition with two milestones. Both this execution and the earlier learning-disabled build passed. A comparison across several comparable changes, repeated with and without learning, would be needed to attribute any benefit to memory. Usage charges, tokens and reviewer effort were unavailable. Native zero-dollar entries are defaults of the provider parser.

## Inspect or repeat

The self-contained evidence archive includes the controller, specification, accepted code, native test results, prompts, worker replies, both memory stores and the offline check. After extraction, run from its top-level directory with Python 3.10 or newer.

```sh
python3 -B verify_record.py
python3 -B postrun/release_replay.py
```

- Read `inbox/02/inputs/` and `inbox/03/answer.json` to see the first curator's evidence and the reviewer's finding. The exact memory delivered to the upgrade builder appears in `run/episodes/M2/attempt_01/prompt.md`.
- Read `run/summary.json` for the controller's decisions and `verification.json` for the checked handoffs, worker roles, independent test rerun and SQLite rows.
- Read `postrun/pilot_activation.json` for the three release decisions and the receipts obtained after activation.
- For a new run using an authenticated Claude Code installation, the original provider charter is included. From `upstream/` run `python3 -B -m threeloop run --config ../project/claude.threeloop.json --run ../my-claude-run` using a fresh output directory. This launches new model calls.

[Three-loop framework at the tested revision](https://github.com/popoloni/loopeng4aiagents/tree/0ec39793ebc6708b84cb9eafad2da16ce7195e87/3-loop)
