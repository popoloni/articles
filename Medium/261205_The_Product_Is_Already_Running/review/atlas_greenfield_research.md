# Atlas findings for a real greenfield route

Reviewed 3 December 2026. Research notes for the article revision; these are not a claim that the proposed PDLC has been validated.

## Snapshot and inspected sources

The current public catalogue remains release **13.7.1**, graph date **2026-12-01**. Root independently confirmed current main commit **9e0af67c0b78d59ee50670326bc8c145e55a32a6**. The following resources were fetched again for this revision:

- [Practice catalogue](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/catalogues/practices.csv)
- [Typed source-to-practice relations](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/practice_links.json)
- [Reviewed chapter relations](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/catalogues/reviewed-chapters.json)
- [Book review and mission map](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/source/book_chapter_review.json)
- [Source catalogue](https://github.com/popoloni/popoloni.github.io/blob/9e0af67c0b78d59ee50670326bc8c145e55a32a6/data/catalogues/all-sources.csv)
- [Specifications and governance topic](https://popoloni.github.io/catalogues/topics/specifications-and-governance.html)
- [Delegated authority and action budgets topic](https://popoloni.github.io/catalogues/topics/delegated-authority-and-action-budgets.html)

## Verified chapter-to-practice path

These are exact `BOOK_CHAPTER_PRACTICE` edges in the reviewed chapter file. They are editorial mappings of authored practice material, not experiments or evidence of causal benefit.

| Chapter | Practice | Meaning for the greenfield route |
|---|---|---|
| [ESA:C02 — From need to a verifiable outcome](https://popoloni.github.io/catalogues/reviewed-chapters.html#ESA%3AC02) | [PAT:067 — Clarify Before Plan](https://popoloni.github.io/catalogues/practices.html#PAT%3A067) | Investigate material assumptions before committing to a solution; define an outcome and compare interventions. |
| [ESA:C03 — Specify behavior and acceptance](https://popoloni.github.io/catalogues/reviewed-chapters.html#ESA%3AC03) | [PAT:043 — Spec-First Generation](https://popoloni.github.io/catalogues/practices.html#PAT%3A043) | Establish authorized behavior and representative scenarios before generating implementation. |
| [ESA:C05 — Design and prototype alternatives](https://popoloni.github.io/catalogues/reviewed-chapters.html#ESA%3AC05) | [PAT:063 — Parallel Implementation Exploration](https://popoloni.github.io/catalogues/practices.html#PAT%3A063) | Compare isolated alternatives against the same behavior; test the assumption most likely to defeat a design. |
| [ESA:C07 — Implement and debug a bounded change](https://popoloni.github.io/catalogues/reviewed-chapters.html#ESA%3AC07) | [PAT:046 — Small Verifiable Chunks](https://popoloni.github.io/catalogues/practices.html#PAT%3A046) | Size increments around a coherent acceptance question and bounded dependencies. |
| [ESA:C08 — Verify the contract independently](https://popoloni.github.io/catalogues/reviewed-chapters.html#ESA%3AC08) | [PAT:014 — Deterministic Failure Harness](https://popoloni.github.io/catalogues/practices.html#PAT%3A014) | Challenge apparently passing checks using controlled failure cases. |
| [ESA:C09 — Review, integrate and release with evidence](https://popoloni.github.io/catalogues/reviewed-chapters.html#ESA%3AC09) | [PAT:082 — Evidence-Pack Provenance](https://popoloni.github.io/catalogues/practices.html#PAT%3A082) | Associate evidence and release decisions with the identified integrated candidate. |
| [ESA:C10 — Evolve with compatible history](https://popoloni.github.io/catalogues/reviewed-chapters.html#ESA%3AC10) | [PAT:015 — Regression Safety Net](https://popoloni.github.io/catalogues/practices.html#PAT%3A015) | Preserve the meaning of recorded decisions once persistent history exists. |

Related exact topic edges: ESA:C02 → `K:Evaluation methodology and baselines`; ESA:C03 → `K:Independent verification and oracles`; ESA:C05 → `K:Architecture and modularity`; ESA:C06 → `K:Delegated authority and action budgets`; ESA:C09 → `K:Operational diagnosis and recovery`. Each has type `BOOK_CHAPTER_TOPIC`.

## A greenfield route already exists in the authored mission map

The exact path in the book review JSON is `books[code=ESA].missions`. The ordered mission map contains:

| ID | Mission | Recorded scope |
|---|---|---|
| G1 | Your first persistent reservation | First durable storage and a public read; print p. 180. |
| G2 | Complete the rules without losing stored work | Identity, conflicts and migration; print p. 187. |
| G3 | Cancel without erasing the past | Compatible cancellation followed by reporting/CLI integration; print p. 194. |
| G4 | Diagnose first, then account for the decision | Read-only diagnosis and whole-cost accounting; print p. 202. |

Two short retrieved outcome excerpts are **“First durable reservation and a public read”** (G1) and **“Request identity, conflicts and explicit migration”** (G2).

The reviewed chapter graph contains `BOOK_CHAPTER_PREPARES_MISSION` edges, including ESA:C03/ESA:C08 → ESA:M:G1 and ESA:C03/ESA:C08/ESA:C10 → ESA:M:G2. The order above is the authored mission sequence; no direct typed G1→G2 progression edge was verified.

The [public practical companion README](https://github.com/popoloni/esa_ai/blob/main/README.md) was also inspected. Its [mission walkthroughs](https://popoloni.github.io/esa_ai/missions/index.html) provide a primary authored companion route. The README carefully limits its retained agent-run evidence: it does not establish human operator acceptance or validate the complete PDLC. Do not turn mission completion claims into an empirical validation claim.

**Our synthesis:** greenfield is an entry condition. When a product retains consequential state, exposes a relied-on interface, or creates customer/organizational commitments, subsequent work must account for that history. This may happen during a pilot, before a formal public launch. The mission map illustrates this transition; the general PDLC claim is ours.

## Relevant practice cards and explicit limitations

- [PAT:045 — Exploratory Vibe Coding](https://popoloni.github.io/catalogues/practices.html#PAT%3A045): define the experiment question, allowed writes/tools/data and stop condition; observe the relevant behavior; conclude with disposal, a further bounded experiment, or an adoption proposal. Adoption needs a separate decision about evidence, ownership and operating obligations. Its checklist is authored guidance, not a validated production-readiness guarantee.
- [PAT:051 — Security-First Development](https://popoloni.github.io/catalogues/practices.html#PAT%3A051): assess the product and development agent separately before generating/adopting change, then connect threats to controls and negative checks. It does not claim all attack paths have been eliminated.
- [PAT:018 — PII and Secret Scrubbing](https://popoloni.github.io/catalogues/practices.html#PAT%3A018): minimize exposure before material reaches context, logs or destinations. Redaction alone does not establish anonymity or authority to disclose.
- [PAT:068 — Progressive Specification](https://popoloni.github.io/catalogues/practices.html#PAT%3A068): authorize useful behavioral increments while keeping open questions and dependencies explicit. Settled independent work may proceed; this is not a requirement to finish every document before learning can begin.
- [PAT:069 — Red-Team Specification](https://popoloni.github.io/catalogues/practices.html#PAT%3A069): search for plausible implementations that obey the words but violate the intended promise. No findings do not establish completeness.
- [PAT:017 — Blast Radius Containment](https://popoloni.github.io/catalogues/practices.html#PAT%3A017), [PAT:034 — Safety and Guardrails: Verification Is Not Authorization](https://popoloni.github.io/catalogues/practices.html#PAT%3A034), and [PAT:083 — Budget-Gated Autonomy](https://popoloni.github.io/catalogues/practices.html#PAT%3A083): constrain execution externally; passing a check or having budget left does not authorize an otherwise forbidden action.

## Exact source-to-practice qualifiers

| Source → practice | Relation and scope | What can safely be said |
|---|---|---|
| [O018](https://popoloni.github.io/catalogues/osmani.html#O018) → PAT:043 and PAT:068 | `INFORMS_PRACTICE`; `thematic` | Practitioner advice about compact, testable, iterative specifications informs these practices; it does not prove completeness or benefit. |
| [F023](https://popoloni.github.io/catalogues/fowler.html#F023) → PAT:005 | `CAUTIONS_PRACTICE`; `boundary` | Declaring a specification authoritative does not establish that its obligations are correct or complete. |
| [W045](https://popoloni.github.io/catalogues/polimi.html#W045) → PAT:051 | `INFORMS_PRACTICE`; `thematic` | Selected security tasks motivate distinct functional/security criteria; the study does not evaluate the whole security-first workflow. |
| [W224](https://popoloni.github.io/catalogues/polimi.html#W224) → PAT:068 | `ILLUSTRATES_PRACTICE`; `reported_application` | Interview-derived requirements iteration is descriptive, not a causal demonstration of a superior process. |
| [W249](https://popoloni.github.io/catalogues/polimi.html#W249) → PAT:043 | `EVALUATES_PRACTICE`; `component_evaluation` | Evaluates specification explicitness on selected tasks; the Atlas records an adjusted comparison that was not significant after Holm correction. |
| [W255](https://popoloni.github.io/catalogues/polimi.html#W255) → PAT:069 | `EVALUATES_PRACTICE`; `component_evaluation` | Evaluates proactive edge-case prompting with trade-offs, not universal defect prevention. |

The original arXiv pages for W224, W249 and W255 were not retrievable in this pass. Their statements above are explicitly Atlas-attributed annotations; avoid presenting them as newly independently verified research findings in the article. The strongest article addition does not require adding these three papers.

## Primary sources checked for the additions

- [Birgitta Böckeler, Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html), 15 October 2025, retrieved directly. It distinguishes spec-first, spec-anchored and spec-as-source approaches and emphasizes unresolved questions about real usage and specification maintenance. Use as a dated exploratory account, not a current tool comparison or controlled proof. Browser ref: `turn388692585view3`.
- [EU GDPR official text, Article 25](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679): relevant data-protection measures enter both the determination of processing means and the processing itself. This supports design-time applicability work when personal-data processing is in scope. It does not mean every prototype needs the same formal assessment. Official search ref: `turn328815898search2`.
- [NIST SSDF project](https://csrc.nist.gov/projects/SSDF) and [SP 800-218 v1.1](https://csrc.nist.gov/pubs/sp/800/218/final): security requirements, secure development environments and tracking security requirements/risks/design decisions are explicit practices/tasks. This supports designing product and development-environment controls early. Guidance becomes binding only through the applicable authority. Official refs: `turn328815898search4`, `turn328815898search3`.

## Five useful article additions — our synthesis

1. **Lead with the common AI-native framework, then show two entry routes.** Creation establishes intended behavior and initial commitments; evolution also reconstructs existing behavior and historical obligations. Both converge on bounded execution, independent acceptance, authorized exposure, observation and retirement. Retain the existing brownfield section as the evolution route.
2. **Give greenfield a discovery and context baseline.** Identify users, current alternatives, observable need, business viability and what evidence would change the investment decision. Record existing organizational, legal, supplier, data and platform constraints even when there is no product repository. No existing product does not imply no inherited obligations.
3. **Create a first behavior and control contract before generation.** Use representative journeys, edge cases, refusals, failure behavior, data boundaries and an independent acceptance basis. Keep implementation plans replaceable; authorize behavior in small increments. Prototype uncertainty may remain explicit without blocking unrelated work.
4. **Separate a learning experiment from adopting its implementation.** State a bounded hypothesis and permitted effects; prefer controlled data and environments appropriate to the task. The next decision is discard, investigate further or propose adoption. Before retained code serves real users, establish maintenance ownership, architecture/data decisions, security/accessibility evidence, operational support and release authority.
5. **Make the creation-to-evolution handover visible.** Retain the initial accepted behavior, deployed configuration, data/schema and dependency versions, ownership, decision history and unresolved issues. The first consequential stored record or customer reliance creates something future changes must account for. This supplies the bridge into the existing preservation, migration, operations and retirement material.

The disruptive contribution is a different unit of work and continuous decision/evidence flow, not simply more documentation: AI explores and implements within a bounded mandate while product owners continually decide what to fund, learn, expose, retain and retire.

## Explicit ESA referral for the article ending

Verified bibliographic identity in the current Atlas book review:

- Author: **Enrico Papalini**.
- Main title: **Engineering Software with Agentic AI**.
- Subtitle: **Reliable Change with Coding Agents**.
- First edition, 2026; the Atlas records first commercial edition 23 November 2026 and production revision 5.6.2 dated 27 November 2026. Production revision is not a new numbered edition.
- Public book link / ASIN: [https://www.amazon.com/dp/B0HSPH86CG](https://www.amazon.com/dp/B0HSPH86CG).
- Public practical companion: [https://popoloni.github.io/esa_ai/](https://popoloni.github.io/esa_ai/).
- Public mission map: [https://popoloni.github.io/esa_ai/missions/index.html](https://popoloni.github.io/esa_ai/missions/index.html).
- Mission-map primary source inspected directly: [popoloni/esa_ai, missions/index.html](https://github.com/popoloni/esa_ai/blob/main/missions/index.html).

Direct web rendering of the Amazon page and companion home returned retrieval errors in this pass. The exact ASIN link and bibliographic identity are verified from the current Atlas metadata; the public companion HTML and README were fetched successfully through the GitHub connector. No current price, availability or Amazon-page contents are claimed.

The companion mission index explicitly separates **Reservation: G1–G4** from **Treasury: B1–B4**. Its descriptions establish these bounded scopes:

| Route | Verified practical scope |
|---|---|
| Greenfield reservation | First durable reservation; subsequent rules; cancellation; integration; diagnosis. The progression retains earlier work and records. |
| Brownfield Treasury | Existing numeric-boundary repair; API extension; bounded provider work and attribution; history under policy changes; selecting the actual ledger and separating recovery decisions. |

Exact brownfield mission titles in the reviewed book map are B1 **Repair a boundary, then implement a new decision**; B2 **Bound the provider and preserve attribution**; B3 **Preserve a decision when policy changes**; B4 **Find the selected state before repairing the code**. The companion HTML uses slightly different reader-facing labels for some missions; retain the book titles when citing the book and the route descriptions when referring to the companion.

Suggested final paragraph, keeping the referral's scope clear:

> Readers who want to practise these engineering decisions can continue with my book, *Engineering Software with Agentic AI: Reliable Change with Coding Agents*. Its practical companion offers two continuous routes: a greenfield reservation service, from its first persistent record through rules, cancellation, integration and diagnosis; and a brownfield Treasury system, covering bounded repairs, provider work, policy changes and recovery. Both routes retain the candidate and its evidence as the system evolves.

Use the Amazon URL for the book title and the mission-map URL for the practical-companion phrase, or cite the book as reference `esa`. This referral is supported as a hands-on engineering guide to both entry routes. Do not extend it into an assertion that the labs validate the new PDLC, establish production readiness, or constitute a complete regulatory programme.
