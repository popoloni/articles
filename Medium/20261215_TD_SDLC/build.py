"""Rebuild the article and artwork. No model calls, internet access or experiments."""
import base64
import csv
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
SOURCE = Path('TD_SDLC.tex')
text = SOURCE.read_text(encoding="utf-8")
title, subtitle = re.findall(r'\\newcommand\{\\article(?:Title|Subtitle)\}\{([^\n]+)\}', text)
byline = 'Enrico Papalini'
date = '15 December 2026'
body = text.split('% BEGIN ARTICLE\n',1)[1].split('% END ARTICLE',1)[0].strip()
figs = re.findall(r'\\art\{([^}]+)\}\{([^}]+)\}\{([^}]+)\}', body)
alt = json.loads(Path('art/alt.json').read_text(encoding="utf-8"))
assets = Path('assets')
assets.mkdir(exist_ok=True)
assert [n for n,_,_ in figs]==list(alt)
assert len(set(i for _,i,_ in figs))==len(figs)

def call(args, data=None):
    p = subprocess.run(args, text=True, input=data, capture_output=True, encoding="utf-8")
    if p.returncode:
        raise RuntimeError(f"{args[0]} returned {p.returncode}\n{p.stdout[-2200:]}\n{p.stderr[-800:]}")
    return p.stdout

def typeset(src,tmp,repeat=1):
    for _ in range(repeat):
        call(["pdflatex","-halt-on-error","-interaction=nonstopmode","-file-line-error",
              "-output-directory="+str(tmp),str(src)])
    log = (tmp / (src.stem+'.log')).read_text(errors='replace')
    errors = [l for l in log.splitlines() if 'Overfull' in l or 'Missing character' in l or 'undefined references' in l]
    if errors:
        raise ValueError([src.name,errors])
    return tmp / (src.stem+'.pdf')

def render(src,name,width=2800):
    with fitz.open(src) as pdf:
        assert len(pdf)==1
        z=width/pdf[0].rect.width
        px=pdf[0].get_pixmap(matrix=fitz.Matrix(z,z),alpha=False)
        im=Image.frombytes("RGB",(px.width,px.height),px.samples)
        im.save(assets/(name+'.jpg'), 'JPEG', quality=96,subsampling=0,optimize=True,dpi=(300,300))
        return f'{im.width} x {im.height}'

def publish():
    # Keep headings and cross-format figure order tied to the LaTeX.
    r=body.replace(r'\newpage','')
    for key,label,cap in figs:
        r=r.replace('\\art{'+key+'}{'+label+'}{'+cap+'}', 'ART'+str(list(alt).index(key))+'HERE')
    r=call(['pandoc','-f','latex','-t','gfm','--wrap=none','--shift-heading-level-by=1'],r)
    r=f'# {title}\n\n*{subtitle}*\n\n**{byline}**  \n{date}\n\n'+r.strip()+'\n'
    for i,(name,label,caption) in enumerate(figs):
        tag = 'ART'+str(i)+'HERE'
        assert r.count(tag)==1
        r = r.replace(tag, f'![{alt[name]}](assets/{name}.jpg)\n\n*{label}. {caption}*')
    Path('TD_SDLC.md').write_text(r,encoding="utf-8")
    content=call(['pandoc','-f','gfm','-t','html5','--wrap=none'],r)
    for name in alt:
        data=base64.b64encode((assets/(name+'.jpg')).read_bytes()).decode('ascii')
        content=content.replace(f'src="assets/{name}.jpg"', f'src="data:image/jpeg;base64,{data}"')
    style="""body {color:#14263D; font: 20px/1.58 Georgia,serif; max-width:750px; margin:4rem auto; padding:0 6vw}
h1,h2,h3 {font-family:system-ui,sans-serif;line-height:1.13;letter-spacing:-.03em}
h1 {font-size:clamp(2.35rem,6vw,3.55rem); margin:0 0 .65em}
h2 {margin-top:2em;font-size:1.65em} h3{margin-top:1.6em;font-size:1.22em;color:#176b8a}
a {color:#126e69;text-underline-offset:.18em} img {width:100%;height:auto;display:block;margin:2.1em auto 0}
p:has(img)+p {margin:.55em 0 2em;font: .84em/1.48 system-ui,sans-serif;color:#526073}
h1+p {color:#526073;font:1.2em/1.43 system-ui,sans-serif} h1+p em {font-style:normal}
h1+p+p {font: .85em/1.6 system-ui,sans-serif;border-bottom:2px solid #ce6b35;padding-bottom:1.35em;margin-bottom:1.6em}
code {font-size:.89em;background:#edf3f7;padding:.03em .18em} @media(max-width:600px){body{font-size:18px;margin:2.4em auto}}
@media print{img{break-inside:avoid} h2,h3{break-after:avoid}}"""
    page='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+html.escape(title)+'</title><style>'+style+'</style></head>\n<body><article>'+content+'</article></body></html>\n'
    Path('TD_SDLC.html').write_text(page,encoding='utf-8')
    assert content.count('data:image/jpeg;base64,')==len(figs)
    print(f"Markdown and offline HTML contain {len(figs)} visuals.")

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        rows=[]
        for name,label,caption in figs:
            pdf=typeset(Path('art')/(name+'.tex'),tmp)
            shutil.copyfile(pdf,assets/pdf.name)
            size=render(pdf,name)
            rows.append([label,name+'.jpg',size,caption,alt[name]])
            print(name,size,flush=True)
        with (assets/'captions.csv').open('w',newline='',encoding='utf-8-sig') as file:
            csv.writer(file).writerows([['Item','JPEG','Pixels','Caption','Alt text']]+rows)
        built=typeset(SOURCE,tmp,2)
        shutil.copyfile(built,built.name)
        with fitz.open(built) as pdf:
            print('PDF pages',len(pdf))
        publish()
