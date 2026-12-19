# How Much Sky Fits on My Balcony?

Enrico Papalini · 19 December 2026

[Read online](https://popoloni.github.io/articles/read/how-much-sky-fits-on-my-balcony/) · [PDF](article.pdf) · [Markdown](article.md) · [LaTeX](article.tex) · [AstroScope](https://popoloni.github.io/astropy/)

## Reading and publishing

Keep `figures/` alongside the article. Its nine JPEGs include the three tables, so the same files work in Markdown and a Medium draft. Use each image once at its reference in the text. The Markdown contains alternative text. Use the captions in the PDF if desired. The PDF uses Lora and Inter. The source falls back to Latin Modern if those fonts are unavailable.

From this directory, compile with XeLaTeX in a current TeX Live installation.

```sh
xelatex -halt-on-error article.tex
xelatex -halt-on-error article.tex
```

## Repeat the two experiments

Use a clean copy of [AstroScope 1.4.2](https://github.com/popoloni/astropy/tree/47c23cff7dbeed5e2bd6671f9bea352dfefdf022) or extract the [iOS distribution](https://popoloni.github.io/astropy/downloads/AstroScope-Balcony-1.4.2-iOS.zip). Point both scripts at the folder containing `config.json`. Both examples run locally without a telescope or personal settings. The commands below assume a desktop with system time zone data including Europe/Rome.

### The workbook and the ceiling

Use Python 3.10 or later. No third-party modules are required.

```sh
python3 check_balcony.py /path/to/AstroScope_Balcony
```

The [Cambridge companion materials](https://www.cambridge.org/practicalastronomy) include `Time_-_Excel.zip` and its workbook `HMSDH.xls`. Compare inputs C3 to C5 and the cached value at H3 with the first line of the output. The script checks the conversion against elapsed seconds. It does not open Excel files or run macros.

For M45, the code checks the angular limit against the arctangent of the ceiling height times the cosine of the offset from straight ahead, divided by the setback. The simulation changes only that setback. The last fully clear samples at 80, 90 and 100 cm are 19:59, 19:41 and 19:22 CET. Partial means the centre clears the opening while the full field fails the clearance criterion. The measurements are illustrative. No physical clipping or exposure quality has been measured.

### The repeated hour

The second experiment needs Astropy on the comparison computer only. For the reference run use a Python version supported by Astropy 8.0.3 in an isolated environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install astropy==8.0.3
.venv/bin/python check_clock.py /path/to/AstroScope_Balcony
```

[Astropy AltAz](https://docs.astropy.org/en/stable/api/astropy.coordinates.AltAz.html) uses the test coordinates, zero elevation, 1010 hPa, 15 °C and 0.55 micrometres. Apparent altitude samples bracket a rising target at 35°. Each comparison ends at the planner’s civil dawn, independently bracketed using the geometric Sun. All four entry differences were under one second in the reference run. The script allows five seconds for reproducibility across environments. The autumn window lasts 5 h 14 min 35 s to the nearest second. These comparisons concern the target centre only.

## Illustrations

The cover, title page and back of the Sansoni edition of Peter Duffett-Smith’s book appear in figures 1, 2 and 8. The app website is shown in figure 1. Figures 4 and 7 combine separate screens captured while testing AstroScope 1.4.2. Figures 3, 5 and 6 illustrate the Cavriglia preset and the two experiments. Figure 9 is Enrico Papalini’s photograph of the Pleiades (M45), reproduced in full at 1896 × 1060 pixels. The measurements and date of the simulation in figure 5 apply only to that example. The Cambridge spreadsheets and third-party software are linked separately.
