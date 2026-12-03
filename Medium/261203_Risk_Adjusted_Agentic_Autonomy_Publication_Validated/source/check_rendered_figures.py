#!/usr/bin/env python3
"""Check real glyph bounds in compiled standalone figure PDFs (PyMuPDF).

These checks complement design_figures.py: they inspect the rendered text, not
just the intended dimensions. Run after ./build.sh. Plot background shading and
point markers are intentionally excluded; framed callouts are checked.
"""
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[1]
expected={'fig01_decision':7,'fig02_risk_anatomy':9,'fig03_frontier':3,'fig04_loops':8,'fig05_learning':8,'fig06_experiment':7}
for key,n in expected.items():
    with fitz.open(ROOT/'.build'/'asset_pdf'/f'{key}.pdf') as doc:
        page=doc[0]
        cards=[d['rect'] for d in page.get_drawings() if d['fill'] is not None and d['color'] is not None and d['rect'].width>30 and d['rect'].height>20]
        assert len(cards)==n,(key,'unexpected number of rendered boxes',len(cards),n)
        spans=[(s['text'],fitz.Rect(s['bbox'])) for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if s['text'].strip()]
        min_margin=float('inf'); count=0
        for card in cards:
            matching=[]
            for text,bbox in spans:
                if (card & bbox).get_area()>0.05:
                    margin=min(bbox.x0-card.x0,card.x1-bbox.x1,bbox.y0-card.y0,card.y1-bbox.y1)
                    assert margin>=1.5,(key,'insufficient rendered text margin',text,round(margin,2))
                    matching.append(text); min_margin=min(min_margin,margin); count+=1
            assert matching,(key,'empty box',card)
        print(f'PASS {key}: {len(cards)} rendered boxes, {count} text spans; minimum text-to-border margin {min_margin:.2f} pt.')
