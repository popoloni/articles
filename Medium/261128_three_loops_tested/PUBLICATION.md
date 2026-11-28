# Medium publication notes

**Title:** The Three Loops, Tested

**Subtitle:** Real Haiku agents, a 3D endless maze game, a third loop that dreams, and the one-line test message that beat every loop

**Suggested tags:** Agentic AI, AI Agents, Software Engineering, Claude, Spec Driven Development

**Series line (optional):** Follow-up to *Beyond the Loop: The Three-Loop Architecture for AI Agents*

## Before publication

1. **Live links.** The article links to three things that exist only once this folder and the rebuilt `docs/` are on `main` and GitHub Pages has deployed:
   - the game at https://popoloni.github.io/articles/play/spark-run/;
   - the reading copy at https://popoloni.github.io/articles/read/three-loops-tested/;
   - this folder at https://github.com/popoloni/articles/tree/main/Medium/261128_three_loops_tested.

   Open all three before you publish on Medium.
2. **Transcripts.** The full agent transcripts (`SparkRun_Transcripts.zip`, 58 MB) are too large for the repository. Attach the zip to a GitHub release of this repository, then put the release URL in `evidence/README.md`, where it says *[link to be added when the release is published]*. The article itself does not link to the transcripts.
3. **Figures.** Upload the eight PNGs from `figures/` at the `![Figure N…]` markers, and paste the italic line under each one as the Medium caption. They are 2× retina, sized for Medium's column.
4. **Tables.** Medium has no table support. Insert the images from `figures/tables/` instead, and use each table's content as its alt text:
   - `table_01.png`: the four experiments (section "The testbed")
   - `table_02.png`: what the stuck agent received ("The one-line fix")
   - `table_03.png`: the gate's verdicts ("The gate that let the poison in")
   - `table_04.png`: memory in the long runs ("The 10 KB rule I made up")
   - `table_05.png`: the six v2 changes ("Three-loop v2")
   - `table_06.png`: v1 variants against v2 ("Three-loop v2")

   Regenerate them with `python3 figures/build_tables.py` if the tables change.
5. **Byline.** Remove the `**Enrico Papalini** · November 2026` line when pasting; Medium shows the author and date itself.
6. **Code.** Keep the two test messages (sections "Loop 2 earns its keep" and "The one-line fix") as inline code, so the field name reads as code.
7. **Keep the limits.** Keep these as they are:
   - the "What this does not prove" section;
   - the p-values next to the claims;
   - the sentence on who did what: Haiku built and dreamed, Claude operated the harness.
8. **Book call to action.** The section "Go deeper: Loop Engineering for AI Agents" is the article's final call to action. Keep it right after the closing line and before the references, as in *Beyond the Loop*. In Medium, make the "→ Get Loop Engineering for AI Agents from Packt" line a standalone paragraph so it reads like a button. Optionally add the book cover from Packt's media kit above it, and click the Packt link once before publishing.
9. **Pac-Man 256** is named only as the inspiration for OVERFLOW. SPARK RUN uses no names, characters, art or sounds from it; keep it that way in anything you add.
10. **Back-link.** After publishing, add the Medium URL to `PUBLICATION.md` of *Beyond the Loop*, or add a line to that article pointing to this follow-up.

## Suggested LinkedIn announcement

In my last article I proposed a three-loop architecture for AI agents: one loop builds, one controls progress, one learns. I demonstrated it with a scripted replay, and said so.

This time I ran it for real. Claude Haiku agents built a 3D endless maze game from a spec, against 165 tests they never saw, with a third loop that "dreams" between tasks to write its own memory.

What I found:
• Loop 2 took first-try success from 82% to 97%.
• Dreamed memory halved the cost of real work, and the active ingredient was a map of the codebase, not volume.
• The gate adopted a poisoned memory. The agent saved itself by writing "SPEC wins".
• 25 of 27 dreamed memories contradicted the spec. A one-cent check fixed most of it.
• Every stall traced back to one test message that said "speed" when the test read `glitchSpeed`.

The revised design, three-loop v2, finished 3 of 3 runs with zero escalations. The code, every log and a playable game are linked in the article.

In an agent system, a test failure message is not a log line. It is a prompt.

[Insert the Medium URL after publication.]

The loops underneath this architecture (contracts, economics, the Ralph controller, a full local AI loop) are covered in my book Loop Engineering for AI Agents, published by Packt: https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404

## Rebuilding

```sh
python3 figures/src/charts.py                                    # Figures 3–8 from evidence/analysis
node figures/src/shots.mjs game /tmp/spark-shots                 # raw screenshots (Playwright)
python3 figures/src/compose_screens.py /tmp/spark-shots figures  # Figures 1–2
python3 figures/build_tables.py                                  # Medium table images
./build_article.sh                                               # article.html (Pandoc)
```
