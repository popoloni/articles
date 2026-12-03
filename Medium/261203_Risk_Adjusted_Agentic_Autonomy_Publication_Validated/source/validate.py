#!/usr/bin/env python3
"""Validate deliverable structure, asset completeness, and illustrative calculations."""
from pathlib import Path
import math,re,subprocess
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
md=(ROOT/'article.md').read_text()
tex=(ROOT/'article.tex').read_text()
refs=re.findall(r'^!\[[^\n]*?\]\(([^\n()]+\.jpg)\)',md,re.M)
keys=re.findall(r'^\\articleasset\{([a-z0-9_]+)\}',tex,re.M)
assert len(refs)==len(set(refs))==len(keys)==len(set(keys))==19
assert len(list((ROOT/'assets_tex').glob('*.tex')))==19
assert sum(s.startswith('figures/') for s in refs)==6
assert sum(s.startswith('formulas/') for s in refs)==7
assert sum(s.startswith('tables/') for s in refs)==6
assert not re.search(r'(?m)^\|.*\|\s*$',md), 'Unexpected native markdown table'
assert 'ASSETPLACEHOLDER' not in md and '@@asset' not in md
assert set(keys)=={Path(ref).stem for ref in refs}
for ref in refs:
    path=ROOT/ref
    assert path.is_file(),path
    with Image.open(path) as im:
        assert im.format=='JPEG' and im.width>800 and im.height>65
        assert im.mode=='RGB'
        im.verify()
    assert (ROOT/'assets_tex'/f'{path.stem}.tex').is_file()
info=subprocess.check_output(['pdfinfo',str(ROOT/'article.pdf')],text=True)
pages=int(re.search(r'^Pages:\s*(\d+)',info,re.M).group(1))
pdftxt=subprocess.check_output(['pdftotext',str(ROOT/'article.pdf'),'-'],text=True)
assert 'How Much Autonomy Can' in pdftxt
assert 'autonomy must earn its place' in pdftxt
assert 'Atlas W252' in pdftxt
assert 'Engineering Software with Agentic AI' in pdftxt
assert all(f'Figure {i}.' in pdftxt for i in range(1,7))
assert all(f'Table {i}.' in pdftxt for i in range(1,7))
assert all(f'Equation {i}.' in pdftxt for i in range(1,8))
for good,harm,cost,expected in [(0.99,.008,15,935),(.96,.0006,30,927),(.94,.0002,50,889)]:
    assert math.isclose(1000*good-cost-5000*harm,expected)
assert math.ceil(math.log(.05)/math.log(.999))==2995
assert round(100*(1-.05**(1/3)),1)==63.2
assert 13*5-60>0 and 12*5-60==0
assert round(141/174*100)==81 and round(169/174*100)==97
print(f'PASS: {pages} PDF pages; 19 unique Markdown JPEG links; 19 corresponding TeX fragments.')
print('PASS: six figures, seven equations and six tables present in the PDF and Markdown.')
print('PASS: JPEG decoding, native Markdown table exclusion and placeholder checks.')
print('PASS: worked-example expected values, reuse break-even and zero-event arithmetic.')
assert round(100*(1-.05**(1/10)))==26 and round(100*(1-.05**(1/20)))==14 and round(100*(1-.05**(1/300)),1)==1.0 and round(.958/.269,1)==3.6
assert round(100*(1-.05**(1/15)))==18 and round(100*(1-.05**(1/5)))==45 and round(1.67+2.16+1.74,1)==5.6
print('PASS: Section 10 bounds (26%, 14%, 1.0% over 300 cases; 18% over 15 runs, 45% over 5), the 3.6x cost ratio and the 5.6 USD total recompute.')
print('PASS: reported first-try and progress-loop percentages round to 81% and 97% (174 Haiku-built episodes).')
