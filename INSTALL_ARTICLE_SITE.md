# Update the public article site without AI

Public site: <https://popoloni.github.io/articles/>. GitHub Pages publishes the
[`docs/`](docs/) directory on the `main` branch of `popoloni/articles`.

The procedure is: **register the article → commit and push its sources → build
and preview → commit and push the generated site → verify the deployment**.
Run the steps in order. If a command fails, stop and resolve its error before
continuing.

## What controls publication

- [`Medium/`](Medium/) contains article text, images and companions.
- [`scripts/article_catalog.json`](scripts/article_catalog.json) is the explicit
  list of articles to include. **Adding a folder does not add an article to the
  site.** Each new article needs one catalogue entry.
- [`scripts/build_article_site.py`](scripts/build_article_site.py) reads article
  text and assets from the current **committed Git revision (`HEAD`)**. It reads
  the catalogue and site CSS/JavaScript from the working directory. Following
  the clean-checkout and commit steps below keeps these inputs aligned.
- [`docs/`](docs/) is generated output. The builder replaces it, including the
  homepage, reading pages, search data, RSS feed, sitemap and playable companions.
  Make corrections in source files and rebuild; do not edit generated HTML.
- Article images and repository links are pinned to the source commit. That
  commit must exist on GitHub for those links to work.

## 1. Check tools and publication destination

On this Mac, open Terminal and run:

```sh
cd /Users/enricopapalini/local_repos/articles
git --version
python3 --version
pandoc --version
gh --version
```

Use Python 3.10 or newer and Pandoc 3.x. The builder uses the Python standard
library; no pip packages or AI service are required. If a tool is missing and
Homebrew is installed, install the missing tools with
`brew install git python pandoc gh`. Run `gh auth login` once if needed.

Confirm the existing Pages configuration:

```sh
gh api repos/popoloni/articles/pages --jq '{html_url,source,build_type}'
```

Expected: URL `https://popoloni.github.io/articles/`, source branch `main`, source
path `/docs`, build type `legacy`. The corresponding GitHub setting is
**Settings → Pages → Deploy from a branch → main → /docs**.

## 2. Start from the current main branch

```sh
git status --short
```

This must print nothing before switching or pulling. If it lists changes, finish
and commit the work you intend to keep before continuing; do not discard it.

```sh
git switch main
git pull --ff-only origin main
git remote get-url origin
```

The remote must identify `popoloni/articles`. A failed fast-forward means local
and remote history need reconciliation; do not force-push.

## 3. Add or revise the article and its catalogue entry

For a new article, place the publication-ready Markdown and all its relative
assets in one directory under [`Medium/`](Medium/). Use the package's publication
notes to select the final Markdown edition. It must contain a level-one heading
(`# Article title`), from which the builder extracts the title. Keep relative
image paths valid, for example `![Figure description](assets/figure.jpg)`.

Add one object to the JSON array in
[`scripts/article_catalog.json`](scripts/article_catalog.json). This is an
**existing entry illustrating the format**; use new values for a new article,
and do not add this entry twice:

```json
{
  "date": "2026-12-05",
  "slug": "the-product-is-already-running",
  "topic": "Agentic engineering",
  "source": "Medium/261205_The_Product_Is_Already_Running/The_Product_Is_Already_Running_v2_2.md",
  "description": "An AI-native framework for greenfield creation and brownfield evolution, using change contracts, preservation contracts, authority and evidence."
}
```

| Field | Rule |
| --- | --- |
| `date` | Archive collection date in `YYYY-MM-DD` form. The site sorts newest first and features the newest entry. |
| `slug` | Unique lowercase letters, digits and hyphens. It becomes `/articles/read/<slug>/`; keep it unchanged after publication to preserve links. |
| `topic` | Reuse an existing topic where appropriate; a new value creates a new filter option. |
| `source` | Exact repository-relative Markdown path, beginning with `Medium/`, including filename case. |
| `description` | Short summary used on the homepage, in metadata and in the RSS feed. |

Separate adjacent objects with a comma; do not add a trailing comma after the
last object. Do not edit the fallback `CATS` list in the builder: this repository
uses the existing JSON catalogue.

For an existing article, edit its source/assets and retain the existing entry.
Update `source` if the canonical filename changed. Preserve the collection date
unless you deliberately want to reorder the archive.

To identify article folders missing from the catalogue, run:

```sh
python3 - <<'PY'
import json
from pathlib import Path
catalog = json.loads(Path('scripts/article_catalog.json').read_text())
included = {Path(a['source']).parts[1] for a in catalog}
missing = sorted(p.name for p in Path('Medium').iterdir()
                 if p.is_dir() and p.name not in included)
print('Article folders not in the catalogue:')
print('\n'.join(missing) if missing else '(none)')
PY
```

This reports candidates; it does not select drafts or register them automatically.
For each article you want published, choose its final Markdown and add its entry.

An optional static playable companion can be registered inside an article entry:

```json
"play": {
  "slug": "spark-run",
  "dir": "Medium/261128_three_loops_tested/game"
}
```

Use a unique companion slug. Its committed directory must contain `index.html`
and all required static files. They are copied to `/articles/play/<slug>/`.

## 4. Commit and push article inputs before building

Set `ARTICLE_DIR` to the actual article directory you added or revised. The value
below is an existing package; replace it for your next article:

```sh
ARTICLE_DIR='Medium/261205_The_Product_Is_Already_Running'
git add -- "$ARTICLE_DIR" scripts/article_catalog.json
git diff --cached --stat
git diff --cached --check
```

For multiple articles, repeat `git add -- "$ARTICLE_DIR"` with each directory.
Inspect the staged files, including images and companions, before committing.
If the sources and catalogue are already committed, skip the commit. Otherwise:

```sh
git commit -m "Add article sources and catalogue entries"
```

Then run:

```sh
git push origin main
git status --short
```

The status must be empty before the first build. When repeating these steps after
a preview correction, only unstaged generated changes under [`docs/`](docs/) may
remain; all article, catalogue and site-template inputs must be committed.
This first push makes commit-pinned images and source links available for preview.
It does not regenerate the site;
the public archive changes after the generated output is pushed in step 7.

## 5. Build from the committed sources

```sh
bash setup_article_site.command --build-only
```

The command uses the existing checkout and the Python/Pandoc builder. It does not
commit or push. Success ends with `Generated N articles; checked M distinct
relative repository targets. Source: <commit>` and the homepage path.

The builder checks duplicate slugs, dates, source titles, committed relative
asset/companion targets and required output files. It does not check external
website availability or article accuracy; check new external links yourself.

Confirm the catalogue and generated records agree:

```sh
python3 - <<'PY'
import json
from pathlib import Path
catalog = json.loads(Path('scripts/article_catalog.json').read_text())
built = json.loads(Path('docs/articles.json').read_text())
assert len(catalog) == len(built), 'Article count mismatch'
assert {a['slug'] for a in catalog} == {a['slug'] for a in built}, 'Article mismatch'
assert built == sorted(built, key=lambda a: a['date'], reverse=True), 'Wrong order'
for article in built:
    assert (Path('docs') / article['url'] / 'index.html').is_file(), article['slug']
print(f"OK: {len(built)} articles; latest: {built[0]['title']}")
PY
git diff --check
```

## 6. Preview the generated site

```sh
python3 scripts/preview_article_site.py --port 8000
```

Open <http://localhost:8000/articles/>. The root URL
<http://localhost:8000/> also works. If port 8000 is occupied, use `--port 8001`
and open the corresponding URL.

Check the newest featured article, each new reading page and its images, search
and topic filtering, the Original Markdown and companion links, and any newly
added playable companion. Press **Ctrl+C** in Terminal to stop the server.

If a correction is needed, edit the source. Repeat steps 4–6 for article or asset
changes so the builder reads the corrected commit. At that point generated
`docs/` changes are expected; keep them unstaged during the source commit and
let the successful rebuild replace them.

## 7. Commit and publish the generated site

```sh
git status --short
git diff --stat
git add -- docs
git diff --cached --stat
git diff --cached --check
```

The staged files should be the generated site. Updates to existing reading pages
are expected: source links are pinned to the new source revision and related
article lists are regenerated. If there are staged changes, run:

```sh
git commit -m "Publish updated article archive"
```

Then publish and record the deployment revision:

```sh
git push origin main
PUBLISHED_SHA="$(git rev-parse HEAD)"
printf 'Expected deployment commit: %s\n' "$PUBLISHED_SHA"
```

Do not use [`scripts/publish_github.sh`](scripts/publish_github.sh) for this step.
That script exports a LaTeX article for Medium; it does not rebuild the website.

## 8. Verify GitHub Pages and the public content

Find the Pages Actions run for the exact commit printed in step 7:

```sh
PAGES_RUN_ID="$(gh run list --repo popoloni/articles --commit "$PUBLISHED_SHA" \
  --limit 20 --json databaseId,name \
  --jq '[.[] | select(.name == "pages build and deployment")][0].databaseId // empty')"
printf 'Pages run: %s\n' "$PAGES_RUN_ID"
```

If the run ID is empty, wait 15 seconds and repeat these two commands. Do not
continue with an empty ID. Then wait for that run and inspect its result:

```sh
gh run watch "$PAGES_RUN_ID" --repo popoloni/articles --exit-status
gh run view "$PAGES_RUN_ID" --repo popoloni/articles \
  --json headSha,status,conclusion,url
```

Deployment is complete only when `status` is `completed`, `conclusion` is
`success`, and `headSha` equals `PUBLISHED_SHA`. If it fails, or no run appears
within five minutes, inspect the
[Pages Actions runs](https://github.com/popoloni/articles/actions) before
attempting another publication. The older `pages/builds/latest` API can keep
reporting a previous commit after a successful Actions deployment; use the
commit-specific Actions result and the live-content check below.

After the build succeeds, verify the live article data against the local build:

```sh
python3 - <<'PY'
import json
import time
from pathlib import Path
from urllib.request import urlopen
expected = json.loads(Path('docs/articles.json').read_text())
url = f'https://popoloni.github.io/articles/articles.json?verify={time.time_ns()}'
with urlopen(url, timeout=30) as response:
    actual = json.load(response)
assert actual == expected, 'Live site differs from the local build; check deployment/cache'
print(f"Live site verified: {len(actual)} articles; latest: {actual[0]['title']}")
PY
git status --short
```

If the live check differs immediately after a successful deployment, wait
30 seconds and repeat it. Finish by opening the
[public archive](https://popoloni.github.io/articles/), refreshing it, and checking
the new reading pages. A successful push alone is not proof of publication.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Article folder is present but no reading page appears | Add its entry to the catalogue, commit it, and repeat the build/publish steps. |
| `cannot read committed article` or an unresolved relative target | Check filename case and relative paths; add and commit missing Markdown/assets, then rebuild. |
| Local edits do not appear in the generated page | Commit source edits first. The builder reads article text from `HEAD`. |
| New image's raw GitHub URL is 404 | Push the source commit used by the build. Check the exact committed asset path. |
| `Install pandoc first` | Install Pandoc and confirm `pandoc --version` works in the same Terminal. |
| Preview reports a missing homepage | Complete step 5 successfully before starting the preview. |
| Existing output is not owned by the generator | Stop and inspect the directory. Do not delete it or create an ownership marker merely to bypass the protection. |
| Push is rejected | Check remote changes; reconcile normally, then rebuild if source inputs changed. Do not force-push. |
| Need to undo a site publication | Use `git revert <site-publication-commit>` on `main`, then push and verify the resulting deployment. Revert the generated-site commit, not unrelated article work. |

For an unchanged catalogue, routine publication starts at step 4 if sources were
edited, or step 5 if all intended inputs are already committed and pushed.
