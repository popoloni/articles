# All Six Tests Passed. One Record Changed.

Enrico Papalini · 15 December 2026

This Medium article introduces the Transition-Driven Software Development Lifecycle within Continuous Product Evolution. The worked example follows a synthetic eligibility service. The order export is a proposed second case.

## Read and publish

- **TD_SDLC.pdf** is the typeset article with vector figures, searchable tables and clickable references.
- **TD_SDLC.md** is the Markdown edition. Keep the adjacent **assets** folder when moving it. Its images are relative links so the extracted article works offline.
- **TD_SDLC.html** is a single-file reading copy with embedded JPEGs. Open it locally to review the article without a Markdown viewer.
- **assets/** contains every figure and table as both a high-resolution JPEG and a vector PDF. Use the JPEGs in article order for Medium. The first column of **assets/captions.csv** gives the display number. The same file provides captions and alt text. The text of the tables is also available in **source_data/tables.md**.

In Medium, use the title and italic subtitle at the top of the Markdown edition. Copy the rendered body beginning with the opening paragraph, then upload the nine JPEGs from assets in their marked positions. Set alt text from the CSV and retain each caption once. Check hyperlinks and image positions in the publication preview. No publishing is automated.

## Edit and rebuild

**TD_SDLC.tex** is the master. All prose, captions and outbound links are in that file. **art/** holds the TikZ drawings, table sources, alt text and shared palette. The visual treatment follows *The Product Is Already Running*, version 2.2, and the TD-SDLC architecture sketches. The diagrams were redrawn for this article. The PDF uses vector originals to keep fine text crisp. All pictures for Markdown and HTML are JPEGs at 2,800 pixels wide.

From this directory with a standard TeX Live installation, compile the article against its supplied assets.

~~~sh
pdflatex -halt-on-error TD_SDLC.tex
pdflatex -halt-on-error TD_SDLC.tex
~~~

For a full rebuild use Python 3.11 or newer, PyMuPDF, Pillow, Pandoc and a complete TeX Live distribution including pdfLaTeX, standalone, TikZ, Latin Modern, titlesec, fancyhdr, microtype and the standard table packages.

~~~sh
python3 build.py
~~~

This command regenerates the JPEGs, vector PDFs, caption list, PDF, Markdown and offline HTML. If you edit a table, update the accessible transcription and check its source data. The SHA-256 manifest identifies the files in the original distribution. Rebuilding can change binary identifiers or timestamps.

## Check the observations

The **source_data** folder includes the recorded replay, the original synthetic fixtures and offline diagnostic, and selected records used for the article. Its README explains how to examine the reported counts. The article package contains no credentials, active signing keys or new TD-SDLC implementation. Reading and rebuilding the publication do not run the diagnostic.
