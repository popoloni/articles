# Source register

## Research reviewed
- Tetyana Leyendecker, *GTNEra® & Xeo-Physics: Killing the Flat Human-in-the-Loop Model*, 12 November 2026, PRG-2026-11-12-0001. Original LinkedIn article: https://www.linkedin.com/pulse/gtnera-xeo-physics-killing-flat-human-in-the-loop-tetyana-leyendecker-rsice/ . Full supplied text reviewed; SHA-256 confirmed against the original uploaded text during finalization. The LinkedIn page itself was not retrievable during finalization; figures referenced by captions only. Research lab: https://gtnera.ai/classes/intro-to-human-ai.html. The underlying simulator and earlier Xeo-Physics annexes were not executed or independently reviewed. The third-party text is not redistributed in this package.
- E. Papalini, *The Economics of AI Loops*, 24 July 2026: https://medium.com/@enrico.papalini/the-economics-of-ai-loops-b79b34a6e4a0
- E. Papalini, *Loop Engineering for AI Agents*, Packt, 2026, Chapter 3: https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404
- E. Papalini, *The Three Loops for AI Agents, Tested*, November 2026: https://medium.com/@enrico.papalini/the-three-loops-for-ai-agents-tested-e5864ede3ad1
- E. Papalini, *How Much Autonomy Can the Evidence Support?*, December 2026: https://medium.com/@enrico.papalini/how-much-autonomy-can-the-evidence-support-8d7992f8547f
- Generic Three-Loop v2 controller: https://github.com/popoloni/loopeng4aiagents/tree/0ec39793ebc6708b84cb9eafad2da16ce7195e87/3-loop (commit 0ec39793ebc6708b84cb9eafad2da16ce7195e87). Seven modules of `3-loop/threeloop` (progress, util, verify, spec, prompts, memory, executor) are copied unmodified and verified byte for byte against their Git blob IDs; see `experiments/results/before_run_manifest.json`. The seven Git blob IDs were also independently confirmed against the pinned remote commit during finalization. The configuration, fixtures, operational gates, oracle, orchestrators and fail-closed wrapper are new research code.

## Historical aggregate reanalysis
Source: `Medium/261128_three_loops_tested/evidence/analysis/l2_retrospective_final.json` in `popoloni/articles`, branch main, blob `4c76c38a888e302b54ec3e3957568a8a16d3ea9b`. The CSV transcribes the `by_run` episode/first-attempt/accepted counts; cohort labels are the interpretation used to reconcile the author's published counts, not copied metadata. https://github.com/popoloni/articles/blob/main/Medium/261128_three_loops_tested/evidence/analysis/l2_retrospective_final.json

`validation_summary.json`, blob `6ae2b63753cecda4c53a3fd76f70b5d6119c5747`, contains M18 pooled-baseline memory cost ratios. The relevant archived data is transcribed below (API-equivalent USD):

- pooled no-memory: [0.586, 0.430, 0.305, 0.452, 0.259, 0.273]
- placebo `pl`: [0.226, 0.493, 0.463]
- raw summaries `rw`: [0.309, 0.429, 0.197]
- dreamed `dr`: [0.121, 0.139, 0.361]
- map `mp`: [0.374, 0.078, 0.154]
- poisoned `px`: [0.248, 0.075, 0.081]

https://github.com/popoloni/articles/blob/main/Medium/261128_three_loops_tested/evidence/analysis/validation_summary.json

Published follow-up reports a separate 35-run Haiku study with a 300-case oracle and 44 operational tests: A (one unguided call) and B (three loops) both had 6/10 strictly correct builds, costing USD 0.27 and USD 0.96 respectively in total. These are author-reported findings; no raw runs from that study were reexecuted in this environment.

Historical analysis is an arithmetic reanalysis of archived aggregates, not an independent replication or audit of every raw session. The scripted experiments and the new live replication are separate from all historical model executions.
SHA-256 of the reviewed GTNEra text: `4af059943e1fce0ed2f19264a8d14b0b6dd23d611d5ee8564932d8f915976409`
