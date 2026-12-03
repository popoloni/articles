# Source provenance and scope

Atlas basis: AI & Software Engineering Knowledge Atlas, v13.7.1, graph snapshot dated 1 December 2026. Its public topic URLs could not be opened directly in the web retrieval environment. The corresponding records were read directly from the `popoloni/popoloni.github.io` repository through the GitHub connection. Links in the article point to the public Atlas.

## Inspected records

The following are exact source paths and Git blob SHAs returned during retrieval. They identify the version actually consulted, rather than assuming the live site is immutable.

| Repository path | Git blob SHA | Use |
|---|---|---|
| `catalogues/chapters/c08.html` | `7d742d0e25c5e526fc5901b8e674b574ba4b536a` | NDSE2 chapter 8; §8.8 and review/acceptance |
| `catalogues/chapters/c12.html` | `5baa44e99572b346593685cb749d1a25fa570a97` | NDSE2 chapter 12; §§12.3, 12.9 and reversible adoption |
| `catalogues/topics/delegated-authority-and-action-budgets.html` | `cc53607f9e297eb16b49176a83b55feee641a3d8` | Authority, limits, Packt and ESA chapters |
| `catalogues/topics/economic-costs-and-return.html` | `398dbfd7f34168bbc0de46694c616a712c36a9ed` | Packt C03/C06, ESA C12, economics |
| `catalogues/topics/independent-verification-and-oracles.html` | `c650f61ed176e9e2364faf48139104a79878149c` | Verification roles, protected checks, chapter links |
| `catalogues/topics/review-capacity-and-maintainers.html` | `4e554262a37e18db93f37e030ea1c2bdbc6e0232` | Review throughput and capacity |
| `catalogues/topics/agent-context-and-persistent-memory.html` | `0f42c1669c9334ad1b911b45749a13d2e9a5d64c` | Persistence, source and revision criteria |
| `catalogues/topics/expect-delegate-observe-decide-edod.html` | `736fadd34251bcb42779fa3d4faf3a265720a05f` | EDOD, named candidate and decision |
| `data/catalogues/practices.csv` | `fbaf96cb55e422fd5bc2706a87d57c6c567588c2` | PAT:017, 027, 033, 034, 052, 059, 060, 082, 083, 084 |
| `data/catalogues/reviewed-chapters.csv` | `c14051c710ce72df996615b766e4827fbffaa4` | PACKT:C03 and ESA:C12 |
| `data/catalogues/osmani.csv` | `3d35c70700f11731cfcfb914064eae0dc54ad7a2` | O010 practitioner article |
| `data/catalogues/fowler.csv` | `c7440d69f35ecbbeb906b6942dff318f4a6f061d` | F033 practitioner experiment |
| `data/catalogues/polimi.csv` | `9f22df6baa8bff6fecea6e3c0499dc121226cf1c` | W197 and W252 preprints |

Repository: <https://github.com/popoloni/popoloni.github.io>. Public Atlas: <https://popoloni.github.io/knowledge-atlas.html>.

## Prior experiments

The numbers attributed to the previous work are the numbers reported by *The Three Loops, Tested* (`Medium/261128_three_loops_tested/article.md` in `popoloni/articles`), not a new audit of the logs or a rerun of the model. The public article, companion and evidence links are included in reference [1].

The first draft used the version of that article in `Three_Loops_Tested_for_articles_repo.zip`, which reported 180 episodes, 147 first-try passes (82%) and 175 after Loop 2. That count included the classic game (M1–M6), which was built by Claude Opus, not Haiku. The corrected article reports 174 Haiku-built episodes, 141 first-try passes (81%) and 169 after Loop 2 (97%); this package uses the corrected figures and states that the starting game was built by Opus.

## Validation revision (2 December 2026)

- Every claim about the previous article was rechecked against its corrected text: 165 hidden tests; the AC-14.2 feedback fix (8 of 8 vs 10 of 16); the poisoned memory adopted by the v1 gate and caught by the agent in 3 of 3 episodes; v2 reaching M20 in 3 of 3 runs with no escalation vs 9 of 13 (p = 0.39); costs roughly at break-even.
- The Atlas identifiers, chapter sections, chapter mappings and link anchors were rechecked against `popoloni/popoloni.github.io` at commit `9e0af67` (v13.7.1). The blob SHAs in the table above match that commit.
- Two Table 5 rows were corrected: F033 (a harness-cost study) moved from Learning to Economics, and W197 (generated tests that preserve injected faults) was added to Evidence, where reference [9] already uses it.
- Labels were aligned: Figure 3 now says "Direct release" like Table 3 and the text; Equation 6 says "net benefit when" for the condition ΔJ > 0.

## Deliberate editorial choices and limits

- The proposed Risk-Adjusted Agentic Autonomy definition, formal decision model, finance-domain example, illustrations and prospective study design are new authorial synthesis. The only new empirical material is the two small tests of Section 10 (references [11] and [12]); their data are in the `example_raaa_campaign` and `example_raaa_m14` folders of `popoloni/loopeng4aiagents`. The decision model itself is not otherwise tested, and the prospective study of Section 9 has not been run.
- The Atlas's chapter guides and catalogue summaries were used as source records, not as full primary papers or a full rereading of the books. The article explicitly states this. The references preserve provenance and known limitations.
- A prior discussion identified the proposed graph node `PR-09`. It was not independently recovered from the inspected current records; the article therefore does not assert that identifier or use it as evidence. The verified NDSE2 Chapter 12 sections and PAT:033/PAT:060 establish the relevant lineage instead.
- The financial example is a simulated data-publication service with made-up amounts and probabilities; it is not connected to a real institution or production service. The prospective empirical claims require a new experiment.
- The public links in the article reflect the retrieved topic paths and recorded source URLs; live browser navigation and original-paper content could not all be reverified in this environment.
