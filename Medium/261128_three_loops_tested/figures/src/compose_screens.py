"""Compose Figures 1 and 2 from the raw game screenshots taken by shots.mjs.

Usage: python3 compose_screens.py <raw screenshot dir> <figures dir>   (requires Pillow)
"""
import sys
from pathlib import Path
from PIL import Image

raw, out = Path(sys.argv[1]), Path(sys.argv[2])
BG, HGAP, VGAP = (6, 18, 12), 36, 12
# Each 2x screenshot is halved to the 900x900 viewport, then the game area is cut out: x from 55 (left column) or 67 (right column).
X0, TILE = (55, 67), (778, 863)


def tile(name, col):
    x = X0[col]
    return Image.open(raw / f'{name}.png').convert('RGB').resize((900, 900), Image.LANCZOS).crop((x, 0, x + TILE[0], TILE[1]))


def grid(names, cols, path):
    rows = (len(names) + cols - 1) // cols
    img = Image.new('RGB', (cols * TILE[0] + (cols - 1) * HGAP, rows * TILE[1] + (rows - 1) * VGAP), BG)
    for i, n in enumerate(names):
        r, c = divmod(i, cols)
        img.paste(tile(n, c), (c * (TILE[0] + HGAP), r * (TILE[1] + VGAP)))
    img.save(path, optimize=True)


grid(['shot_overflow2d', 'shot_overflow3d_chase'], 2, out / '01_overflow_hero.png')
grid(['shot_title', 'shot_classic3d_chase', 'shot_overflow3d_top', 'shot_overflow3d_first'], 2, out / '02_game_screens.png')
print('Figures 1 and 2 written to', out)
