"""Comparison images for Diego: for each floor, the photo (cells of that floor
outlined) next to a render of data/palais-1/etage-*.txt.
Usage: compare.py cells.json [outdir]   (cells.json from sample.py)"""
import json, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from level_v2 import read_floor, FLOOR_FILES  # noqa: E402

I0, J0 = -16, -15
C = {(c['i'] - I0, c['j'] - J0): c for c in json.load(open(sys.argv[1]))}
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'dist/aide'
FLOOR_COL = {'-1': (125, 70, 35), 'RC': (200, 110, 45), '1': (235, 175, 50), '2': (240, 170, 125)}
COL = {'#': (150, 150, 150), 't': (215, 225, 110), 'b': (40, 60, 170), 'v': (130, 50, 150),
       'r': (215, 55, 45), 'n': (20, 20, 20), '@': (240, 110, 160), 'H': (200, 80, 200),
       'E': (20, 20, 20), 's': (150, 150, 150), 'P': (110, 60, 30), 'C': (25, 40, 110),
       'T': (30, 110, 70), 'G': (90, 170, 80), 'O': (40, 60, 170), '2': (170, 215, 130),
       '3': (215, 55, 45), '5': (240, 140, 40), 'R': (215, 55, 45), 'K': (230, 110, 40), 'M': (60, 160, 60)}
LABEL = {'P': '•', 'E': 'E', 'n': 'N', 'r': '|', 's': '<', '@': '@', 'H': 'H', 'O': '—', 'C': 'C',
         'T': 'T', '2': '2', '3': '3', '5': '5', 'R': 'R', 'K': 'K', 'v': 'v'}
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
    FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
    FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
except Exception:
    F = FS = FT = None
photo = Image.open(ROOT / 'docs/carte-v2.jpg').convert('RGB')
NAME = {'-1': 'étage -1', 'RC': 'rez-de-chaussée (RC)', '1': 'étage 1', '2': 'étage 2'}
FILEKEY = {'-1': 'm1', 'RC': 'rc', '1': '1', '2': '2'}
S = 22

for f, fn in FLOOR_FILES.items():
    rows, _ = read_floor((ROOT / 'data/palais-1' / fn).read_text(encoding='utf-8'))
    H = len(rows); W = max([len(r) for r in rows] + [41]); rows = [r.ljust(W) for r in rows]
    m = 24
    rend = Image.new('RGB', (W * S + m + 4, H * S + m + 4), 'white'); d = ImageDraw.Draw(rend)
    for x in range(W):
        if x % 5 == 0: d.text((m + x * S + 2, 4), str(x), fill=(0, 0, 200), font=FS)
    for y in range(H):
        if y % 5 == 0: d.text((2, m + y * S + 4), str(y), fill=(0, 0, 200), font=FS)
    for y in range(H):
        for x in range(W):
            ch = rows[y][x]
            if ch == ' ': continue
            X, Y = m + x * S, m + y * S
            base = FLOOR_COL[f] if ch not in '#s' else COL['#']
            d.rectangle([X, Y, X + S - 1, Y + S - 1], fill=base)
            if ch not in '.#':
                pad = 0 if ch in 'b@HvrnEtRK' else 3
                d.rectangle([X + pad, Y + pad, X + S - 1 - pad, Y + S - 1 - pad], fill=COL[ch])
                if ch in LABEL:
                    fc = (255, 255, 255) if ch in 'nECTO' else (0, 0, 0)
                    d.text((X + 6, Y + 3), LABEL[ch], fill=fc, font=F)
            d.rectangle([X, Y, X + S - 1, Y + S - 1], outline=(255, 255, 255))
    # photo crop with this floor's cells outlined
    ph = photo.copy(); dp = ImageDraw.Draw(ph)
    for y in range(H):
        for x in range(W):
            if rows[y][x] not in ' #' and (x, y) in C:
                dp.polygon([tuple(p) for p in C[(x, y)]['p']], outline=(0, 255, 255), width=3)
    pts = np.array([C[(x, y)]['p'] for x in (0, W - 1) for y in (0, H - 1)]).reshape(-1, 2)
    x0, y0 = pts.min(axis=0).astype(int) - 10; x1, y1 = pts.max(axis=0).astype(int) + 10
    crop = ph.crop((x0, y0, x1, y1))
    crop = crop.resize((int(crop.width * rend.height / crop.height), rend.height))
    out = Image.new('RGB', (crop.width + rend.width + 30, rend.height + 40), 'white')
    out.paste(crop, (0, 40)); out.paste(rend, (crop.width + 30, 40))
    do = ImageDraw.Draw(out)
    do.text((10, 8), f'{NAME[f]} : photo (cases de l\'étage entourées en cyan) / transcription '
                     f'data/palais-1/{fn}', fill=(0, 0, 0), font=FT)
    OUT.mkdir(parents=True, exist_ok=True)
    out.save(OUT / f'transcription-{FILEKEY[f]}.png', optimize=True)
    print(OUT / f'transcription-{FILEKEY[f]}.png', out.size)
