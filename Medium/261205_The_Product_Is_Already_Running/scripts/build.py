#!/usr/bin/env python3
"""Build the article, vector assets and a Medium-friendly Markdown/HTML edition.

Authoritative prose: content.tex. Authoritative illustrations/tables: their .tex
sources. Citations share references.json. No Markdown copy is maintained by hand.
Requirements: Python 3, pdflatex, pandoc, PyMuPDF and Pillow; normal TeX Live packages.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STEM = "The_Product_Is_Already_Running_v2_2"
TITLE = "The Product Is Already Running"
SUBTITLE = "An AI-native framework for greenfield creation and brownfield evolution"

def run(args: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess:
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"Command failed: {' '.join(args)}\n{result.stdout[-7000:]}\n{result.stderr[-3000:]}")
    return result

def latex_escape(text: str) -> str:
    mapping = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(mapping.get(c, c) for c in text)

def compile_tex(source: Path, destination: Path, passes: int = 1) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    for _ in range(passes):
        run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", f"-output-directory={destination}", str(source)], ROOT)
    pdf = destination / (source.stem + ".pdf")
    if not pdf.exists() or pdf.stat().st_size < 1000:
        raise RuntimeError(f"No usable PDF: {pdf}")
    return pdf

def jpeg_from_pdf(pdf: Path, jpg: Path, width: int = 2800) -> dict:
    doc = fitz.open(pdf)
    if len(doc) != 1:
        raise RuntimeError(f"Standalone asset must be one page: {pdf}")
    page = doc[0]
    pix = page.get_pixmap(matrix=fitz.Matrix(width / page.rect.width, width / page.rect.width), alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    im.save(jpg, "JPEG", quality=96, subsampling=0, optimize=True, dpi=(300, 300))
    return {"width": im.width, "height": im.height, "format": "JPEG", "pdf_points": [page.rect.width, page.rect.height]}

def make_references(refs: list[dict]) -> None:
    rows = [r"\begin{thebibliography}{99}", r"\setlength{\itemsep}{3pt}", r"\setlength{\parskip}{0pt}"]
    for ref in refs:
        rows.append(r"\bibitem{" + ref["id"] + "} " + latex_escape(ref["author"]) + ". " + r"\emph{" + latex_escape(ref["title"]) + "}. " + latex_escape(ref["venue"]) + ", " + latex_escape(ref["date"]) + ". " + r"\href{" + ref["url"] + r"}{Read source.} " + r"\textit{" + latex_escape(ref["kind"]) + ".}")
    rows.append(r"\end{thebibliography}")
    (ROOT / "references.tex").write_text("\n".join(rows) + "\n", encoding="utf-8")

def medium_export(content: str, refs: list[dict], manifest: list[dict]) -> tuple[Path, Path]:
    by_id = {r["id"]: (i + 1, r) for i, r in enumerate(refs)}
    replacements = {}
    counts = {"figure": 0, "table": 0}
    def replace_asset(m: re.Match) -> str:
        kind = "figure" if m.group(1) == "articlefigure" else "table"
        counts[kind] += 1
        name, caption = m.group(2), m.group(3)
        token = f"PDLCASSETTOKEN{len(replacements) + 1:03d}"
        label = f"{kind.title()} {counts[kind]}"
        replacements[token] = f"![{caption}](assets/{name}.jpg)\n\n*{label}. {caption}*"
        found = next((x for x in manifest if x["id"] == name), None)
        if found is None:
            raise RuntimeError(f"Asset missing: {name}")
        found.update({"kind": kind, "number": counts[kind], "caption": caption, "alt": caption})
        return "\n\n" + token + "\n\n"
    export = re.sub(r"\\(articlefigure|articletable)\{([^{}]+)\}\{([^{}]+)\}", replace_asset, content)
    def replace_cite(m: re.Match) -> str:
        parts = []
        for key in m.group(1).split(","):
            num, ref = by_id[key.strip()]
            parts.append(r"\href{" + ref["url"] + "}{[" + str(num) + "]}")
        return ", ".join(parts)
    export = re.sub(r"\\cite\{([^{}]+)\}", replace_cite, export)
    if re.search(r"\\(?:begin\{(?:equation|align|displaymath)|\[)|\$", export):
        raise RuntimeError("A formula was added. Export it as a standalone LaTeX asset and insert it using an article asset macro before publication.")
    temp = ROOT / "build" / "medium_input.tex"
    temp.write_text(export, encoding="utf-8")
    result = run(["pandoc", str(temp), "--from=latex", "--to=gfm", "--wrap=none", "--shift-heading-level-by=1"])
    md = f"# {TITLE}\n\n## {SUBTITLE}\n\n**Enrico Papalini**  \n5 December 2026 · Version 2.2\n\n" + result.stdout.strip()
    for token, value in replacements.items():
        if md.count(token) != 1:
            raise RuntimeError(f"Asset token lost or duplicated: {token}")
        md = md.replace(token, value)
    md += "\n\n## References and further reading\n\nThe sources below serve different purposes: empirical studies, practitioner arguments, technical patterns, legal requirements and a curated knowledge graph. They support parts of the reasoning; they do not collectively certify the proposed lifecycle. Sources and statutory passages were checked on 5 December 2026.\n\n"
    for i, ref in enumerate(refs, 1):
        md += f"{i}. {ref['author']}. [{ref['title']}]({ref['url']}). {ref['venue']}, {ref['date']}. *{ref['kind']}.*\n\n"
    md_path = ROOT / (STEM + ".md")
    md_path.write_text(md, encoding="utf-8")
    html_path = ROOT / (STEM + ".html")
    run(["pandoc", str(md_path), "--from=gfm", "--to=html5", "--standalone", "--metadata", f"title={TITLE}", "--include-in-header", str(ROOT / "scripts" / "preview_styles.html"), "--output", str(html_path)])
    return md_path, html_path

def validate(content: str, refs: list[dict], manifest: list[dict], pdf: Path, md: Path) -> dict:
    original = (ROOT / 'history' / 'v1' / 'content.tex').read_text(encoding='utf-8')
    blocks = [p.strip() for p in original.strip().split('\n\n')
              if p.strip() and not p.strip().startswith(r'\section{')]
    missing = [p for p in blocks if p not in content]
    # Version 2.2 is a rewrite approved by the author: the Version 1 text is no longer required verbatim.
    # The counts below are informational; history/v1 and history/v2.1 keep the earlier sources.
    preservation = {
        'status': 'not enforced (Version 2.2 rewrite approved by the author)',
        'baseline_file': 'history/v1/content.tex',
        'baseline_sha256': hashlib.sha256(original.encode()).hexdigest(),
        'original_blocks': len(blocks),
        'preserved_verbatim_blocks': len(blocks) - len(missing),
        'removed_or_rewritten_blocks': len(missing),
        'original_sections_retained': sum(1 for h in re.findall(r'\\section\{([^{}]+)\}', original) if '\\section{' + h + '}' in content),
        'original_sections': len(re.findall(r'\\section\{([^{}]+)\}', original)),
        'original_references_retained': len({r['id'] for r in json.loads((ROOT / 'history' / 'v1' / 'references.json').read_text(encoding='utf-8'))} & {r['id'] for r in refs}),
    }
    if preservation['original_references_retained'] != len(json.loads((ROOT / 'history' / 'v1' / 'references.json').read_text(encoding='utf-8'))):
        raise RuntimeError('An original reference was dropped')
    (ROOT / 'review' / 'preservation_report.json').write_text(
        json.dumps(preservation, indent=2) + '\n', encoding='utf-8')
    ids = {x["id"] for x in refs}
    used = {k.strip() for m in re.finditer(r"\\cite\{([^{}]+)\}", content) for k in m.group(1).split(",")}
    if used - ids:
        raise RuntimeError(f"Unresolved references: {used - ids}")
    text = md.read_text(encoding="utf-8")
    if any(t in text for t in ["PDLCASSETTOKEN", r"\articlefigure", r"\articletable", r"\cite{", "TODO", "TBD"]):
        raise RuntimeError("Unresolved Markdown placeholder")
    links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    if len(links) != len(manifest):
        raise RuntimeError("Markdown asset count mismatch")
    for link in links:
        path = ROOT / link
        if path.suffix != ".jpg" or not path.exists():
            raise RuntimeError(f"Invalid image link: {link}")
        with Image.open(path) as image:
            image.verify()
    if re.search(r"^\|.*\|$", text, re.M):
        raise RuntimeError("A Markdown table escaped rasterization")
    doc = fitz.open(pdf)
    full_text = "\n".join(p.get_text() for p in doc)
    if "[?]" in full_text or "??" in full_text:
        raise RuntimeError("Unresolved PDF reference")
    for section in re.findall(r"\\section\{([^{}]+)\}", content):
        normalized = re.sub(r"\s+", " ", full_text)
        if section not in normalized:
            raise RuntimeError(f"PDF section missing: {section}")
    logs = list((ROOT / "build").rglob("*.log"))
    issues = []
    for log in logs:
        if log.stem == "test" or log.name == "pdflatex.log":
            continue
        for line in log.read_text(errors="replace").splitlines():
            if any(x in line for x in ["Overfull", "Underfull", "Missing character", "undefined references", "undefined on input"]):
                issues.append({"file": str(log.relative_to(ROOT)), "message": line})
    if issues:
        raise RuntimeError("LaTeX layout/reference issues: " + json.dumps(issues))
    body = text.split("## References and further reading")[0]
    body = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", body)
    body = re.sub(r"\]\([^)]+\)", "]", body)
    return {"status": "passed", "edition": "2.2", "pdf_pages": len(doc), "article_words_approx": len(re.findall(r"\b[\w'-]+\b", body)), "references": len(refs), "cited_references": len(used), "figures": sum(x['kind']=='figure' for x in manifest), "table_images": sum(x['kind']=='table' for x in manifest), "jpg_assets": len(links), "all_images_exist": True, "unresolved_citations": False, "raw_markdown_tables": False, "formulas": 0, "latex_layout_issues": issues, "source_of_prose": "content.tex", "preservation": preservation, "visual_review": {"status": "manual; not performed by this script", "report": "review/visual_review.txt", "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest()}}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-assets", action="store_true", help="Reuse already compiled standalone assets")
    args = parser.parse_args()
    for name in ["assets", "build", "review"]:
        (ROOT / name).mkdir(exist_ok=True)
    refs = json.loads((ROOT / "references.json").read_text(encoding="utf-8"))
    make_references(refs)
    manifest = []
    for source in sorted([*(ROOT / "figures").glob("*.tex"), *(ROOT / "tables").glob("*.tex")]):
        asset_pdf = ROOT / "assets" / (source.stem + ".pdf")
        if not args.skip_assets or not asset_pdf.exists():
            compiled = compile_tex(source, ROOT / "build" / source.stem)
            shutil.copyfile(compiled, asset_pdf)
        jpg = asset_pdf.with_suffix(".jpg")
        dimensions = jpeg_from_pdf(asset_pdf, jpg)
        manifest.append({"id": source.stem, "source": str(source.relative_to(ROOT)), "pdf": str(asset_pdf.relative_to(ROOT)), "jpg": str(jpg.relative_to(ROOT)), **dimensions, "sha256": hashlib.sha256(jpg.read_bytes()).hexdigest()})
    compiled = compile_tex(ROOT / (STEM + ".tex"), ROOT / "build" / "article", passes=3)
    pdf = ROOT / (STEM + ".pdf")
    shutil.copyfile(compiled, pdf)
    content = (ROOT / "content.tex").read_text(encoding="utf-8")
    md, html = medium_export(content, refs, manifest)
    (ROOT / "asset_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    report = validate(content, refs, manifest, pdf, md)
    (ROOT / "build_report.json").write_text(json.dumps(report,indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status":"built","pdf":str(pdf),"markdown":str(md),"html":str(html),**report},indent=2))

if __name__ == "__main__":
    main()
