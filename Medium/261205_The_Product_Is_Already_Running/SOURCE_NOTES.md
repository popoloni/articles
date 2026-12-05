# Source and editorial notes

Reviewed for the article dated 3 December 2026, revalidated on 5 December 2026 (Version 2.1) and extended with the eligibility pilot evidence (Version 2.2). These notes describe the supporting work; they are not part of the Medium article body.

## Four starting references

1. **The AI-native SDLC playbook, Louis Claxton, Anthropic.** The English primary text was consulted alongside the supplied Italian URL. The article explicitly recognizes its nonlinear lifecycle, enterprise controls and legacy integration. It does not claim that these issues are absent from Anthropic's playbook.
2. **Anthropic Just Killed AI Agents, Nick Babich, UX Planet.** The direct page exposed a member preview. Substantial primary-domain indexed text supplied the qualified position on skills, subagents and evaluation. The bibliography uses 2026 rather than inventing a calendar day from inconsistent relative timestamps. The headline is not treated as an empirical finding or a literal abandonment of agents.
3. **Do LLM-Generated Skills Make Better AI Data Scientists?, Wei-Jung Huang, arXiv:2607.07504v1.** The primary paper was retrieved through its indexed arXiv record when the supplied literal HTML URL did not load. The article limits the interpretation to generated prompt-prefix skills in the tested single-shot task setup.
4. **Unskilled Skills, the watcher, Medium.** The primary text and displayed byline/date were consulted. The article uses the practical arguments about controls and evaluation; it does not repeat sweeping claims about model cognition or imply that scripts make an entire agent deterministic.

## Knowledge Atlas traversal

The reviewed snapshot was release 13.7.1, graph date 1 December 2026, commit `9e0af67c0b78d59ee50670326bc8c145e55a32a6`.

Relevant inspected files include:

- [Source catalogue at the inspected commit](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/catalogues/all-sources.csv)
- [Practice catalogue at the inspected commit](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/catalogues/practices.csv)
- [Typed source-to-practice relationships](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/practice_links.json)
- [Book and chapter review](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/source/book_chapter_review.json)

Specific connections used in the synthesis:

- W246 to PAT:027, Maker-Checker: `ILLUSTRATES_PRACTICE`, reported application.
- W246 to PAT:054, Migration as Learning: `INFORMS_PRACTICE`.
- W197 to PAT:015, Regression Safety Net: `CAUTIONS_PRACTICE`.
- ESA:C10 to PAT:015: historical decision meaning and compatible evolution.
- F016 to PAT:017 and PAT:079: execution boundaries and supply-chain review.
- W199 to PAT:077 and PAT:082: distinct security checks and evidence provenance.
- B035 to PAT:058: policy questions with an explicit requirement for current legal verification.

The article discloses that its author maintains the Atlas. The Atlas organizes relevant evidence and cautions; it is not represented as an independent experiment validating the entire proposed PDLC.

## Primary research and legal checks

The regression, Bloomberg migration and vulnerability-patching papers were checked against primary arXiv text. Author names and submission dates were verified. The article distinguishes an industrial experience report from controlled evidence and does not generalize benchmark results into universal production rates.

The legal section uses official EU sources for DORA, Delegated Regulation 2024/1774 and GDPR, and the Commission's current AI Act overview. It preserves the microenterprise qualification for DORA Article 8, the narrower statutory meaning of a legacy ICT system, and the post-change timing of RTS Article 17(2). It does not claim that every rule applies to every organization or AI use. No blanket AI Act high-risk application date is asserted.

The AI Act's underlying legislative source is [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj), read with applicable amendments. The article's regulatory discussion is a design input for an organizational applicability process, not a complete legal inventory.

## Editorial and visual decisions

- The article is written for readers who know product work but have not read the cited materials.
- New concepts are explained when introduced. Specialist labels such as “oracle” were removed from the diagrams.
- The two contracts are working records that can live in existing tools.
- Traceable operational relationships are required; buying a new graph platform is not assumed.
- The diagrams depict the proposed framework. They contain no empirical data or claimed validation rates.
- The first edition had four TikZ figures and two LaTeX tables. Version 2 retains all six and adds two TikZ figures and one comparison table. Vector PDFs are used in the print edition. All nine are exported to JPG for the Markdown edition.
- No mathematical formulas were needed.

## Version 2: current Atlas review and greenfield additions

The public repository was checked again on 3 December 2026. Main still resolved to commit `9e0af67c0b78d59ee50670326bc8c145e55a32a6`, release 13.7.1. The revision is a deeper traversal of that snapshot, not an invented Atlas version upgrade.

New exact authored chapter/practice mappings inspected include:

- ESA:C02 → PAT:067, Clarify Before Plan.
- ESA:C03 → PAT:043, Spec-First Generation.
- ESA:C05 → PAT:063, Parallel Implementation Exploration.
- ESA:C10 → PAT:015, Regression Safety Net.

These have type `BOOK_CHAPTER_PRACTICE`. The greenfield route G1–G4 is the ordered authored mission sequence in `source/book_chapter_review.json`; no direct G1→G2 graph edge is claimed. PAT:045 Exploratory Vibe Coding supports the explicit disposal/further-experiment/adoption decision. The detailed inspected URLs, relationship scopes and source limitations are in `review/atlas_greenfield_research.md`.

The general proposal that greenfield work acquires preservation concerns when meaningful state or reliance appears is our synthesis. The mission map illustrates it; it does not experimentally validate the proposed PDLC.

### New primary legal and security checks

The expanded regulatory section additionally cites Article 16 of [Delegated Regulation 2024/1774](https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj), addressing requirements approval and proportionate testing/approval before ICT systems are used within its scope. It also cites Article 28(4) of [DORA](https://eur-lex.europa.eu/eli/reg/2022/2554/oj), placing ICT supplier assessments before the relevant contractual commitment. Existing verified passages remain unchanged. Current applicability is still an organizational determination, and the article does not turn these financial-sector rules into universal duties for every prototype.

The new greenfield security material uses [NIST SP 800-218, SSDF v1.1](https://csrc.nist.gov/pubs/sp/800/218/final) as recommendations, including requirements, development-environment protection, checking criteria and design risk assessment. It does not imply that this guidance itself grants authority or that another model session establishes independent approval.

### ESA reference and practical companion

The final referral and reference 16 identify Enrico Papalini, *Engineering Software with Agentic AI: Reliable Change with Coding Agents*, first edition, 2026. The title/subtitle and commercial edition metadata were checked in the Atlas's `source/book_chapter_review.json` and `source/book_publications.json` at the inspected commit.

The exact author-supplied [Amazon link](https://www.amazon.com/dp/B0HSPH86CG) is corroborated by that metadata. Direct Amazon page fields were not retrievable; no claim about current price or availability is made.

The practical companion's [eight-mission index](https://popoloni.github.io/esa_ai/missions/index.html) was read through its [primary GitHub HTML](https://github.com/popoloni/esa_ai/blob/main/missions/index.html). It identifies a greenfield Reservation route (G1–G4) and a brownfield Treasury route (B1–B4). Those are **ESA mission identifiers**, distinct from the article's **framework decision identifiers G0–G7**. The article uses descriptive mission scopes in its final referral to avoid that label collision. The companion's displayed version is 5.6; this is not assumed to be the article version or a new book edition.

### Preservation and editorial scope

All 72 original prose/asset blocks remain verbatim in Version 2. Original section headings, all 15 original references, four original diagrams and two original tables are retained. The opening framework and greenfield material are additions; the prior opening example now introduces brownfield evolution. The new comparison table explains how the existing decision system applies to both routes. Version 1 sources and PDF are included for traceability. The new article is the top-level Version 2 PDF/Markdown/HTML and `content.tex`.


## Version 2.1: validation against primary sources (5 December 2026)

Each external source was opened at its primary page. Verified: Claxton's playbook (Anthropic, 21 August 2026);
Huang et al., arXiv 2607.07504 (56 tasks, nine model configurations, generated skills 67.5% vs no skill 68.3%, four
generated skills as flat prompt prefixes, single-shot); the regression-test study, arXiv 2610.11835 (8 October 2026;
injected faults; tests generated by Claude Haiku 4.5; fault-enforcing tests 8.4%-16.9% against fault-revealing
2.4%-4.8%); the Bloomberg report, arXiv 2611.05457 (v1 submitted 4 November 2026; the Atlas records 3 November); the
patching study, arXiv 2610.10150 (7 October 2026); DORA, Regulation (EU) 2022/2554, Article 3 (legacy ICT system),
8(3), 8(7), 25(2) and 28(4); Delegated Regulation (EU) 2024/1774, Article 16 and Article 17(1)-(2); GDPR Articles 25,
32 and 35. The Atlas relations named in the article were rechecked in `data/practice_links.json`,
`data/catalogues/all-sources.csv` and `source/book_chapter_review.json` at commit `9e0af67`.

The new Section "A first test with Haiku" reports the companion examples in `examples/`. Their numbers come from
`examples/observed/run-1/analysis.txt` and the per-run `judge.json` files; the notes quoted in the section were read by
hand, because the keyword flag in the judge over-reports the threshold defect.


## Version 2.2: the eligibility pilot (Set B)

The second set of experiments was received as two archives, `PDLC_Live_Run_Evidence.zip` and
`PDLC_Thesis_Assessment_Evidence.zip`, with their reports (`PDLC_Live_Run_Findings.md`, `PDLC_Thesis_Assessment.md`).
They are included unchanged under `evidence/`. What was checked:

- The four offline checks were rerun on 5 December 2026 on copies of the archives (`verify_record.py`,
  `postrun/release_replay.py`, `score_sweep/score_sweep.py`, `operating_checks/check.py`). Outputs were byte-identical
  to the shipped `score_results.json`, `observations.jsonl` and `operating_checks/observations.json`; the live-run audit
  printed PASS, the pilot printed HOLD, HOLD, RELEASE and 19 passing policy scenarios.
- Numbers used in the article, read from the raw files: the live run's attempts (1 and 1) and six passing tests
  (`verification.json`); the rehearsal's comparison (feature-only check passed both candidates; full suite 5 of 6 for
  the faulty candidate and 6 of 6 for the repair, `case/observed/validation/ci/*/verify.json`; the planted lesson flagged
  and absent from the next prompt, `results.json`); the score replay (101/101 for both model-built upgrades; for the
  faulty upgrade 101 correct new requests, 0 preserved histories, 10 changed labels at scores 60–69 and 91 changes of
  the policy version only, `score_results.json`); the rollback and retirement observations
  (`operating_checks/observations.json`).
- The controller commit `0ec39793ebc6708b84cb9eafad2da16ce7195e87` exists on `origin/main` of
  `popoloni/loopeng4aiagents`; the archive's `UPSTREAM.json` lists 17 files matched by git blob hash.
- Stated limits carried into the article: workers were ChatGPT agent sessions relayed by a local adapter and an
  operator; no operating-system isolation between agent roles; the fault rehearsal and the planted lesson used scripted
  responses; approvals, identities, audience data and calendar time were fixtures; billing, tokens and reviewer effort
  were not measured; the score replay is post hoc input coverage, not independent builds.
- The regression-test study's generator model (Claude Haiku 4.5) was confirmed in the paper text.
