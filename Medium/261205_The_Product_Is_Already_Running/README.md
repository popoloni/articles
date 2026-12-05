# The Product Is Already Running

**Author:** Enrico Papalini  
**Edition:** Version 2.2, 5 December 2026  
**Subtitle:** An AI-native framework for greenfield creation and brownfield evolution

## What this edition is

Version 2.2 rewrites the article for a reader who starts from nothing. It opens with the thesis and the five claims it
implies, each marked as supported, shown or open. It then teaches the framework through one running example (an
eligibility service whose policy cutoff moves from 60 to 70, where an old request and a new one at the same score have
different correct answers), a vocabulary section, the framework and its two entry paths, a section of corner cases,
and the evidence from two independent sets of experiments:

- **Set A**, the author's pre-registered examples: 60 Claude Haiku sessions (`examples/`).
- **Set B**, an independent eligibility pilot: ChatGPT agent sessions through the unmodified three-loop controller,
  a scripted fault rehearsal, an exhaustive replay of all 101 scores and two operating checks (`evidence/`).

The refined thesis: the unit of AI-native product development is an authorized product transition, and when agents
make implementation cheap, the decisive work moves into the preservation contract — deciding with authority which
existing behaviors are promises and turning that decision into checks that can fail. Whether the whole lifecycle beats
a competent existing process is stated as untested, with the study that could prove it wrong.

The author approved rewriting the earlier text. Every earlier reference is kept; the Version 1 and Version 2.1 sources
are kept under `history/`. `CHANGELOG.md` lists what changed.

## Read or publish

- `The_Product_Is_Already_Running_v2_2.pdf` is the typeset article (21 pages) with vector figures, tables and linked
  references.
- `The_Product_Is_Already_Running_v2_2.md` is the Medium-friendly edition. All seven figures and six tables are JPG
  images; prose and references remain editable text.
- `The_Product_Is_Already_Running_v2_2.html` is a local reading and copying preview. Keep its `assets` folder beside it.
- `assets/*.jpg` contains the 13 publication images, each 2,800 pixels wide; `assets/*.pdf` the vector originals.

The article contains no mathematical formulas (the one bound it states is written in words).

### Preparing a Medium draft

1. Extract the complete package so the Markdown, HTML and `assets` folder remain together.
2. Use the HTML preview or Markdown as the source for the article text.
3. Place each JPG at its figure or table position; copy its caption and alt text from the Markdown or
   `asset_manifest.json`.
4. Review the draft at desktop and mobile widths, especially the six table images.
5. References 5 and 7 point to `Medium/261205_The_Product_Is_Already_Running/examples` and `.../evidence` in
   `popoloni/articles`. If the package is published under another folder, change those two `url` fields in
   `references.json` and rebuild.

## Edit and rebuild

`content.tex` is the authoritative article text. The build derives the Markdown and HTML from it. The main LaTeX file
(`The_Product_Is_Already_Running_v2_2.tex`) defines the PDF layout. `figures/` contains seven standalone TikZ drawings
and `tables/` six standalone LaTeX tables; both compile to vector PDF and are rendered to JPG for the online edition.
`references.json` supplies the citation metadata, in order of first citation.

Requirements: Python 3.10 or later; TeX Live or MiKTeX with `pdflatex`, Latin Modern, TikZ/PGF, `standalone`,
`tabularx`, `booktabs`, `microtype`, `geometry`, `titlesec`, `caption`, `fancyhdr`, `parskip`, `enumitem`, `needspace`,
`hyperref`, `bookmark` and `etoolbox`; Pandoc 3.x; Python packages `PyMuPDF` and `Pillow`.

```bash
python3 scripts/build.py                 # rebuild all editions and assets
python3 scripts/build.py --skip-assets   # text-only revision
```

Insert a figure or table with `\articlefigure{file_stem}{Plain-text caption}` or `\articletable{file_stem}{Plain-text
caption}`. Captions stay plain text. The exporter stops on raw mathematical environments rather than silently dropping
an equation from the Markdown.

## Evidence in this package

- `examples/` — Set A: services, contracts, hidden judges, pre-registration with two disclosed amendments, the driver,
  and for each of the 60 runs the prompt, verdict, files written by the agent and the compressed transcript.
  See `examples/README.md`.
- `evidence/eligibility_pilot_live_run/` and `evidence/eligibility_pilot_assessment/` — Set B as received:
  specification, hidden tests, the controller at commit `0ec3979`, prompts, worker replies, memory stores, the score
  replay and operating checks. Their offline checks (`verify_record.py`, `postrun/release_replay.py`,
  `score_sweep/score_sweep.py`, `operating_checks/check.py`) were rerun on 5 December 2026 and reproduced the
  published outputs byte for byte. They make no model calls.

## Validation and provenance

`build_report.json` records the build, citation resolution, asset dimensions and LaTeX layout checks.
`review/visual_review.txt` records the page inspection. `review/preservation_report.json` reports, for information,
how much Version 1 text survives verbatim; it is no longer enforced. `asset_manifest.json` gives filenames, captions,
alt text and checksums. `SOURCE_NOTES.md` records the source checks and the scope of the evidence.

The Atlas snapshot used is release 13.7.1, repository commit `9e0af67c0b78d59ee50670326bc8c145e55a32a6`.
