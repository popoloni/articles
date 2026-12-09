"""Convert the canonical LaTeX manuscript to Medium-ready Markdown.

Medium renders no LaTeX. Display equations become JPEG images (figures/eq_NN.jpg, rendered by pdflatex at one
fixed scale and centred on a fixed-width canvas so every equation shows at the same type size), with a Unicode
version as alt text. Inline math becomes Unicode text. Figures and tables keep their numbered captions.
Requires pandoc, pdflatex (standalone class), pdftoppm and Pillow.
"""
from pathlib import Path
import re, subprocess, tempfile, shutil
from PIL import Image

ROOT = Path(__file__).resolve().parent
FIG = ROOT / 'figures'

# ---------------------------------------------------------------- inline TeX -> Unicode
SUB = dict(zip('0123456789+-=()aehijklmnoprstuvx', '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ'))
SYM = {r'\lambda': 'λ', r'\tau': 'τ', r'\Delta': 'Δ', r'\sum': 'Σ', r'\geq': '≥', r'\leq': '≤', r'\approx': '≈',
       r'\times': '×', r'\in': '∈', r'\qquad': '   ', r'\cdot': '·', r'\mathbb{E}': '𝔼', r'\mathcal{O}': '𝒪', r'\,': ' '}


def _sub(group: str) -> str:
    g = group.replace(' ', '')
    if g and all(c in SUB or c == ',' for c in g):
        return ''.join(SUB.get(c, c) for c in g)
    return '\x00' + (g if len(g) == 1 else '(' + g + ')')  # placeholder, so the next pass does not re-subscript it


def _group(s: str, i: int):
    """Return (content, end) of the brace group starting at s[i] == '{'."""
    depth = 0
    for j in range(i, len(s)):
        depth += {'{': 1, '}': -1}.get(s[j], 0)
        if depth == 0:
            return s[i + 1:j], j + 1
    return s[i + 1:], len(s)


def _fracs(s: str) -> str:
    while '\\frac{' in s:
        k = s.index('\\frac{')
        num, e1 = _group(s, k + 5)
        den, e2 = _group(s, e1) if e1 < len(s) and s[e1] == '{' else ('', e1)
        s = s[:k] + f'({_fracs(num)})/({_fracs(den)})' + s[e2:]
    return s


def tex_to_unicode(s: str) -> str:
    s = re.sub(r'\\(?:mathrm|text|mathit)\{([^{}]*)\}', r'\1', s)
    for k, v in SYM.items():
        s = s.replace(k, v)
    s = _fracs(s)
    s = re.sub(r'_\{([^{}]*)\}', lambda m: _sub(m.group(1)), s)
    s = re.sub(r'_([A-Za-z0-9])', lambda m: _sub(m.group(1)), s)
    s = s.replace('{', '').replace('}', '').replace('\\', '')
    s = re.sub(r'\s*([=<>≥≤≈])\s*', r' \1 ', s).replace('\x00', '_')
    s = re.sub(r'Δ\s+', 'Δ', s)
    return re.sub(r' +', ' ', s).strip()


def inline(m: re.Match) -> str:
    u = tex_to_unicode(m.group(1))
    return f'*{u}*' if re.search(r'[A-Za-zΔτλΣ𝒪]', u) else u


# ---------------------------------------------------------------- display TeX -> image
PRE = r"""\documentclass[border={10pt 6pt 10pt 6pt}]{standalone}
\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{amsmath,amssymb}
\begin{document}$\displaystyle %s$\end{document}"""
CANVAS_W = 2000  # every equation sits on the same width, so Medium scales them all alike


def render(tex: str, out: Path) -> None:
    body = ' '.join(re.sub(r'\\label\{[^}]*\}', '', tex).split()).rstrip('.,').strip()  # a blank line would end math mode
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / 'e.tex').write_text(PRE % body)
        subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'e.tex'], cwd=t, check=True, capture_output=True)
        subprocess.run(['pdftoppm', '-r', '360', '-png', '-singlefile', 'e.pdf', 'e'], cwd=t, check=True)
        im = Image.open(t / 'e.png').convert('RGB')
    if im.width > CANVAS_W - 80:
        im = im.resize((CANVAS_W - 80, int(im.height * (CANVAS_W - 80) / im.width)), Image.LANCZOS)
    canvas = Image.new('RGB', (CANVAS_W, im.height + 40), 'white')
    canvas.paste(im, ((CANVAS_W - im.width) // 2, 20))
    canvas.save(out, quality=95, subsampling=0)


def main():
    raw = subprocess.check_output(['pandoc', '--from=latex', '--to=markdown+tex_math_dollars', '--standalone', '--wrap=none',
                                   'article.tex'], cwd=ROOT, text=True)
    meta, body = raw.split('---\n', 2)[1:]
    abstract = re.search(r'abstract: \|\n(.*?)\n(?:author|date|title):', meta, re.S).group(1).strip()
    abstract = re.sub(r'\n\s+', ' ', abstract)
    source = (ROOT / 'article.tex').read_text()
    counts = {'figure': 0, 'table': 0}; images = {}; labels = {}
    for match in re.finditer(r'\\begin\{(figure|table)\}(?:\[[^]]*\])?(.*?)\\end\{\1\}', source, re.S):
        kind, block = match.groups(); counts[kind] += 1
        path = re.search(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}', block).group(1)
        cap = re.search(r'\\caption\{(.*)\}', block).group(1).replace(r'\%', '%').replace(r'\&', '&')
        cap = re.sub(r'\\textit\{([^{}]*)\}', r'*\1*', cap)
        cap = re.sub(r'\\textsuperscript\{\\textregistered\}', '®', cap)
        cap = re.sub(r'\$([^$]+)\$', lambda m: tex_to_unicode(m.group(1)), cap)
        label = re.search(r'\\label\{([^}]+)\}', block).group(1)
        name = f'{kind.title()} {counts[kind]}'
        images[path] = (name, cap); labels[label] = str(counts[kind])

    def image(m):
        path = m.group(1); name, cap = images[path]
        return f'![{name}]({path})\n\n*{name}. {cap}*'
    body = re.sub(r'^!\[.*?\]\((figures/[^)]+)\)(?:\{[^\n]*\})?$', image, body, flags=re.M)
    body = re.sub(r'\[(?:[^\n]*?)\]\(#([^)]*)\)\{reference-type="ref" reference="[^"]*"\}', lambda m: labels.get(m.group(1), m.group(1)), body)
    body = re.sub(r'^(#+ .*?) \{#[^\n]*\}$', r'\1', body, flags=re.M)

    def refs(m):
        return '\n\n'.join(f'{i}. {p.strip()}' for i, p in enumerate(re.split(r'\n\s*\n', m.group(1).strip()), 1))
    body = re.sub(r'^::: enumerate\n(.*?)\n:::+$', refs, body, flags=re.S | re.M)
    body = body.replace(r'\[', '[').replace(r'\]', ']')

    for old in FIG.glob('eq_*.jpg'):
        old.unlink()
    n = 0

    def display(m):
        nonlocal n
        n += 1
        tex = m.group(1)
        out = FIG / f'eq_{n:02}.jpg'
        render(tex, out)
        alt = tex_to_unicode(re.sub(r'\\label\{[^}]*\}|\\boxed|\\left|\\right|\\begin\{aligned\}|\\end\{aligned\}|&', ' ', tex).replace('\\\\', '; '))
        alt = ' '.join(alt.split()).replace('^', '')
        return f'\n\n![{alt}](figures/{out.name})\n\n'
    body = re.sub(r'\$\$(.*?)\$\$', display, body, flags=re.S)
    body = re.sub(r'(?<![\\$])\$([^$\n]+)\$', inline, body)
    body = re.sub(r'\n{3,}', '\n\n', body)
    body = re.sub(r'(?m)^ +(?=\S)', '', body)  # pandoc leaves a space where an equation split a paragraph
    assert '$' not in body, 'TeX math left in Markdown'
    assert '\\label' not in body and '\\begin' not in body, 'LaTeX left in Markdown'
    header = ('# Beyond Useful Outcomes\n\n## Measuring the Economics and Development of Agentic AI Systems\n\n'
              '**Enrico Papalini · 9 December 2026**\n\n**Abstract.** ' + tex_to_abstract(abstract) + '\n\n')
    (ROOT / 'article.md').write_text(header + body.strip() + '\n')
    assert len(re.findall(r'^!\[(Figure|Table) ', body, re.M)) == len(images)
    print('Markdown regenerated:', counts, 'equations rendered:', n)


def tex_to_abstract(a: str) -> str:
    return re.sub(r'(?<!\\)\$([^$\n]+)\$', inline, a)


if __name__ == '__main__':
    main()
