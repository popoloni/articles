# How Much Autonomy Can the Evidence Support?

**Risk-Adjusted Agentic Autonomy and the Economics of Verified Outcomes**  
Enrico Papalini · December 2026

**Publication revision: collision-free figure redesign (December 2026), with a validation revision on 2 December 2026 that aligns the prior-experiment figures with the corrected *The Three Loops, Tested* and fixes Table 5, Figure 3, Figure 5, Equation 6 and reference [1]. See `BUILD_REPORT.txt`.**

This package contains the English article, its fully editable LaTeX source, the PDF, and a publication-ready Markdown edition. The proposed decision framework builds on the Three-Loop Architecture and the Knowledge Atlas. It distinguishes reported findings from a hypothetical financial-workflow example, a prospective experimental design and, in Section 10, two small pre-registered Haiku-only tests whose data are in the companion `example_raaa_campaign` and `example_raaa_m14` folders.

## Files

- `article.pdf` — compiled A4 publication, with vector TikZ figures, typeset equations and tables, and clickable links.
- `article.md` — Markdown article for GitHub or Medium. All figures, displayed formulas and tables are embedded as relative JPG references; keep the accompanying folders together.
- `article.tex` — canonical editable article text, captions, formatting and references.
- `assets_tex/` — six TikZ drawings, seven equation fragments, and six table fragments. These are shared by the PDF and the JPG exporter.
- `figures/`, `formulas/`, `tables/` — the 19 rendered JPG images (300 dpi, white background).
- `source/common.tex` — shared typography, colors, TikZ and table styles.
- `build.sh`, `source/build.py`, `source/validate.py` — reproduce the PDF and Markdown assets and perform structural checks.
- `source/design_figures.py` — deterministic figure layouts, explicit orthogonal connector routing, and geometric clearance checks.
- `source/check_rendered_figures.py` — checks actual text margins inside all 42 compiled vector boxes (requires PyMuPDF).
- `SOURCE_NOTES.md` — source provenance, exact Atlas repository records and limitations.
- `PUBLICATION.md` — publishing guidance.
- `BUILD_REPORT.txt`, `SHA256SUMS.txt` — build/validation report and package integrity manifest.

## Rebuild

From the package root, with Python 3, Pillow, a TeX Live installation containing pdfLaTeX, TikZ, standalone, Latin Modern and the packages in `source/common.tex` and `article.tex`, plus Pandoc and Poppler (`pdftoppm`, `pdfinfo`, `pdftotext`):

```bash
./build.sh
python3 source/validate.py
python3 source/design_figures.py --check
python3 source/check_rendered_figures.py  # optional extra rendered-text check; install pymupdf
```

Edit `article.tex` to change the text or captions. Each `\articleasset{key}{caption}` references `assets_tex/key.tex`. Edit those fragments to change tables and equations. For the six diagrams, edit `source/design_figures.py` and run `python3 source/design_figures.py` to regenerate the editable TikZ fragments with the layout checks. You may instead edit TikZ directly; in that case the geometry manifest is no longer authoritative until the generator is updated. `--check` verifies that the current fragments match the checked design. The rebuild compiles the main article twice, renders each fragment through a standalone LaTeX document and produces high-quality JPGs with a white margin. It derives Markdown from the article body; the titles in the exporter should also be updated if the article title or author changes. Temporary files are in `.build/` and are excluded from the delivered archive.

To verify the original package, before modifying it:

```bash
sha256sum -c SHA256SUMS.txt
```

## Scope and evidence

The new decision model and worked numbers are proposed, not experimentally validated; Section 10 reports two small tests of the method (35 Haiku runs on one specification, and 15 on the SPARK RUN failure-message case) that do not validate them. The previous Three-Loop study is discussed using its own reported results and limitations. The Atlas v13.7.1 topic, chapter and source records were consulted through its GitHub repository. The public Atlas links are retained in the article. The linked primary studies were not independently re-read for this package; the article explicitly uses the Atlas's descriptions rather than presenting them as fresh primary-source reviews. See `SOURCE_NOTES.md`.
