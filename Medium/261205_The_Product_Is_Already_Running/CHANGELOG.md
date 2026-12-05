# Version 2.2 — 5 December 2026

## Request

Compare the findings of an independent evaluation (the eligibility pilot) with the Haiku examples of Version 2.1,
refine the thesis using all the evidence, and write the article for a reader who knows nothing: thesis first, then
explanation, corner cases and empirical evidence. The author approved rewriting the earlier text.

## What changed

1. **Thesis first.** A new opening section states the thesis in one sentence, defines a product transition and the
   four things it requires, and lists five claims with their status. The refinement: when agents make implementation
   cheap, the decisive work moves into the preservation contract — classifying existing behavior with authority and
   turning the classification into checks that can fail.
2. **Running example.** The eligibility service with a policy cutoff moving from 60 to 70, where an old request and a
   new request at score 65 have different correct answers. New Figure 2 shows the three score zones, the two
   contracts and how a faulty upgrade changes the visible label in only 10 of 101 scores.
3. **Vocabulary section** defining each term once.
4. **Framework and paths condensed.** The earlier sections on contracts, decision points, after-release decisions,
   loops and the operational graph are consolidated into one framework section; greenfield and brownfield are each
   one section with bold lead-ins. All six earlier figures and Tables 1–3 are kept.
5. **Corner cases.** Eleven cases from the running example and both sets of experiments, each ending with what the
   framework requires.
6. **Evidence from two sets.** Set A (60 pre-registered Haiku sessions, Table 4) and Set B (ChatGPT agent sessions
   through the unmodified three-loop controller at commit `0ec3979`, a scripted fault rehearsal, an exhaustive replay
   of all 101 scores in Table 5, release, rollback and retirement checks). Table 6 maps each claim to observations and
   a status. Set B's offline checks were rerun and reproduced byte for byte; every number in the text was checked
   against the raw files of both sets.
7. **How the thesis could be proven wrong.** The discovery study, the execution-and-operation study, the conditions
   under which the proposal loses, and the sample size needed (59 failure-free transitions for a 5% bound).
8. **References** reordered by first citation; two added (the three-loop controller at commit `0ec3979`, and the
   eligibility pilot evidence). All 15 Version 1 references and both Version 2 additions are kept.
9. **Package.** Files renamed to `_v2_2`; Set B evidence added under `evidence/`; Version 2.1 sources kept under
   `history/v2.1`; the build no longer requires the Version 1 text verbatim (it now only fails if an original
   reference is dropped) and reports retention for information.

# Version 2.1 — 5 December 2026

## Validation and corrections

1. Checked every cited source against its primary page: the Anthropic playbook (author, date, lifecycle claims); the
   arXiv papers by Huang et al. (56 tasks, nine configurations, 67.5% vs 68.3%, four generated skills as prompt
   prefixes), the regression-test study (injected faults, one model), the Bloomberg report and the patching study;
   Babich, "Unskilled Skills", Parallel Change, the supply-chain article and SSDF; DORA Articles 3, 8(3), 8(7), 25(2)
   and 28(4); Delegated Regulation (EU) 2024/1774 Articles 16 and 17(1)-(2); GDPR Articles 25, 32 and 35. The article's
   statements about them hold.
2. Checked every Knowledge Atlas claim against `popoloni/popoloni.github.io` at commit `9e0af67`: W246 to PAT:027
   (illustrates), W197 to PAT:015 (cautions), PAT:053, PAT:045, ESA:C02/C03/C05/C10 mappings, B035 to PAT:058, F016 and
   W199 relations, the ESA mission routes. They hold.
3. Corrected the Bloomberg report date to 4 November 2026 (arXiv v1); the Atlas records 3 November.
4. Reference notes: DORA now lists Article 28(4), which the article cites; the RTS note mentions Article 16; the Atlas
   note lists the practices and chapter mappings the article actually uses (it named PAT:051 and PAT:076, which the
   article does not use, and omitted PAT:045, PAT:053 and the ESA chapter mappings).
5. Table headers: `\color` at the start of a `p` column added a blank line above every header row in Tables 1-3;
   replaced with `\textcolor`.
6. Figure 1 footer now says the obligations apply "from the first consequential action", as the caption and text say,
   instead of "from the first experiment".
7. `scripts/build.py` overwrote `build_report.json` without the retained-section and retained-reference counts and
   replaced the visual-review record with a string; it now computes both counts, stops if an original section heading
   is lost, records the PDF hash for the manual visual review, and also fails on underfull boxes.

## New evidence

8. New section "A first test with Haiku", Table 4 and reference 17: two pre-registered examples, 60 Haiku sessions
   (`examples/`). Brownfield: regression suites written from current behaviour rejected the correct fix in 10 of 10
   runs with code only, 7 of 10 with the approved policy, 1 of 10 with a preservation contract (p < 0.001 and
   p = 0.02). Greenfield: no failures in any condition; the predicted effects were not observed.

The original blocks of Version 1 remain verbatim (the build checks them). Six figures and four tables.

# Version 2 — 3 December 2026

## Requested revision

Open with the AI-native framework; add a greenfield path with regulatory and information-security constraints; preserve all previously written content; add an ending reference to ESA as a hands-on guide to both greenfield and brownfield.

## Additions and reorganization

1. Added an opening overview of Continuous Product Evolution with an original TikZ map. The original thesis and design-proposal qualification now appear at the beginning.
2. Retained the two-contract model and added its greenfield interpretation.
3. Moved the four starting-source explanations after the framework and contracts, so the article leads with its proposal.
4. Added a full greenfield route: demand and alternatives, bounded discovery, first commitments and independent expectations, controlled prototyping, explicit adoption/rework/disposal, first-release operation and the emergence of preservation obligations.
5. Moved the original eligibility-service opening and its contract example into the brownfield section. All existing brownfield material remains.
6. Retained the G0–G7 decision tables and added a comparison table explaining different starting evidence for the two paths.
7. Added specific first-implementation and pre-contract supplier points, with existing EU reference entries, plus greenfield development-environment controls.
8. Added planned-versus-verified graph records, greenfield examples for the three loops and evaluation of both entry paths.
9. Expanded the closing recap and the explanation of the Knowledge Atlas's contribution, with newly verified greenfield chapter/practice and mission relationships.
10. Added an explicit ESA hands-on referral, Amazon link, practical companion link and reference 16.

## Preservation and outputs

All 72 original prose/asset blocks, all 10 original sections, all 15 original references, four original figures and two original tables are retained. The build checks original blocks against `history/v1/content.tex` and stops if one is missing or changed.

Version 2 has six TikZ figures and three LaTeX tables. All nine become high-resolution JPG assets in Markdown/HTML and vector assets in the PDF. The main manuscript remains the shared source across formats. There are no mathematical formulas in this edition.

The original PDF, manuscript and reference metadata are retained under `history/v1`. Build and visual-review results are provided separately.
