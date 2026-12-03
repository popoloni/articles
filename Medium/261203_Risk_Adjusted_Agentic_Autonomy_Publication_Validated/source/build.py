#!/usr/bin/env python3
"""Compile the canonical LaTeX article; render shared TeX assets as JPG; derive Markdown."""
from pathlib import Path
import re, subprocess, concurrent.futures, os, sys, json, shutil
from PIL import Image, ImageChops
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
BUILD=ROOT/'.build'
ASSET_BUILD=BUILD/'asset_pdf'
ASSET_BUILD.mkdir(parents=True, exist_ok=True)
(BUILD/'logs').mkdir(exist_ok=True)
for folder in ('figures','formulas','tables'): (ROOT/folder).mkdir(exist_ok=True)

def run(cmd, log=None, stdin=None):
    p=subprocess.run(cmd, input=stdin, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if log is not None: Path(log).write_text(p.stdout)
    if p.returncode != 0: raise RuntimeError(f"{cmd[0]} failed: {p.stdout[-6500:]}")
    return p.stdout

def dest(key):
    return ('figures' if key.startswith('fig') else 'formulas' if key.startswith('eq') else 'tables')+'/'+key+'.jpg'

def asset(key):
    tex=ASSET_BUILD/(key+'.tex')
    tex.write_text(r'\documentclass[border=7pt]{standalone}'+'\n'+r'\input{source/common.tex}'+'\n'+r'\begin{document}\color{ink}\input{assets_tex/'+key+r'.tex}\end{document}'+'\n')
    run(['pdflatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(ASSET_BUILD),str(tex)],BUILD/'logs'/f'{key}.txt')
    pdf=ASSET_BUILD/(key+'.pdf'); png=ASSET_BUILD/(key+'.png')
    run(['pdftoppm','-png','-r','300','-singlefile',str(pdf),str(png.with_suffix(''))])
    with Image.open(png) as im:
        rgb=im.convert('RGB')
        # Trim excess whitespace, then add a consistent 28 px white border.
        diff=ImageChops.difference(rgb,Image.new('RGB',rgb.size,'white')).convert('L')
        box=diff.point(lambda v: 255 if v>12 else 0).getbbox()
        if not box: raise RuntimeError('Empty asset: '+key)
        crop=rgb.crop(box)
        result=Image.new('RGB',(crop.width+56,crop.height+56),'white');result.paste(crop,(28,28))
        result.save(ROOT/dest(key),format='JPEG',quality=96,subsampling=0,optimize=True,dpi=(300,300))
        dims=result.size
    return {'asset':key,'file':dest(key),'width_px':dims[0],'height_px':dims[1]}

def export_markdown():
    source=(ROOT/'article.tex').read_text()
    body=source.split('% BEGIN ARTICLE',1)[1].split('% END ARTICLE',1)[0]
    rx=r'^\\articleasset\{([a-z0-9_]+)\}\{(.+)\}$'
    records=[]
    def placeholder(m):
        key,cap=m.groups(); token='ASSETPLACEHOLDER'+str(len(records)+1)+'END'
        # Convert TeX in the caption (e.g. escaped percent signs) back to Markdown.
        cap=run(['pandoc','-f','latex','-t','gfm','--wrap=none'],stdin=cap).strip()
        records.append((token,key,cap)); return '\n'+token+'\n'
    body=re.sub(rx,placeholder,body,flags=re.M)
    assert len(records)==len(list((ROOT/'assets_tex').glob('*.tex'))),f'{len(records)} markers do not match assets'
    md=run(['pandoc','-f','latex','-t','gfm','--wrap=none'],stdin=body)
    md=re.sub(r'^(#{1,5}) ', lambda m: '#'+m.group(1)+' ', md, flags=re.M)
    for token,key,cap in records:
        assert md.count(token)==1,(key,token)
        alt=cap.replace('[','(').replace(']',')')
        md=md.replace(token,f'![{alt}]({dest(key)})\n\n*{cap}*')
    title='# How Much Autonomy Can the Evidence Support?\n\n*Risk-Adjusted Agentic Autonomy and the Economics of Verified Outcomes*\n\n**Enrico Papalini · December 2026**\n\n'
    (ROOT/'article.md').write_text(title+md)
    return records

keys=sorted(p.stem for p in (ROOT/'assets_tex').glob('*.tex'))
# Main PDF compiles the original vector TikZ and native tables/math, not the JPGs.
for attempt in (1,2):
    run(['pdflatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(BUILD),'article.tex'],BUILD/'logs'/f'article-{attempt}.txt')
shutil.copy2(BUILD/'article.pdf',ROOT/'article.pdf')
with concurrent.futures.ThreadPoolExecutor(max_workers=min(5,os.cpu_count() or 2)) as ex:
    records=list(ex.map(asset,keys))
markers=export_markdown()
(BUILD/'asset_manifest.json').write_text(json.dumps(records,indent=2)+'\n')
print(f'Compiled article.pdf; exported article.md with {len(markers)} JPG assets.')
print('\n'.join(f'{r["file"]} ({r["width_px"]} x {r["height_px"]})' for r in records))
