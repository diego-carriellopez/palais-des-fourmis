"""Control images for Diego (docs/palais-2/):
- controle-transcription.png : the photo, calibrated grid, doubtful cells
  outlined and numbered (numbers = list of docs/palais-2/TRANSCRIPTION.md)
- comparaison.png : photo (left) and the map rebuilt from master.txt (right)
- etages.png : the two floor files (etage-1 white, etage-m1 brown) as images
Usage: controle.py
"""
import json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / 'docs/palais-2'
I0, J0 = -34, -21
C = {(c['i'] - I0, c['j'] - J0): c for c in json.load(open(HERE / 'cells.json'))}
M = [l.rstrip('\n') for l in open(HERE / 'master.txt', encoding='utf-8')]
W = max(len(r) for r in M); H = len(M); M = [r.ljust(W) for r in M]
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F = lambda s: ImageFont.truetype(BOLD, s)

# doubtful cells: number -> list of (x, y)   (same numbers as TRANSCRIPTION.md)
DOUBTS = {
    1: [(22, 22), (43, 26)],
    2: [(49, 15), (51, 17), (46, 16), (46, 17)],
    3: [(39, 34), (38, 34)],
    4: [(16, 12), (15, 12)],
    5: [(22, 14), (23, 15)],
    6: [(45, 20), (45, 22)],
    7: [(50, 26), (50, 28), (39, 30)],
    8: [(1, 37), (13, 37), (23, 37), (23, 28)],
    9: [(15, 2), (15, 1)],
    10: [(29, 11), (29, 12)],
    11: [(32, 32), (37, 3)],
    12: [(45, 35), (46, 35)],
}

COL = {' ': (235, 235, 235), '#': (130, 130, 130), 'd': (140, 80, 40), 'w': (250, 250, 250),
       'B': (30, 70, 200), 'E': (30, 70, 200), 'P': (230, 40, 30), 'T': (20, 120, 40),
       'V': (170, 230, 90), 'S': (240, 80, 180), 'Z': (20, 20, 20), '^': (20, 20, 20),
       'j': (250, 220, 40), 'v': (150, 40, 200), 'n': (0, 0, 0), 'r': (200, 120, 30),
       'D': (0, 0, 0), '*': (250, 200, 0), 'H': (200, 150, 230)}
LETTER = {'E': 'E', 'Z': 'K', '^': '^', 'D': 'D', '*': '*', 'H': 'H', 'r': 'r', 'n': 'n',
          'V': 'V', 'S': 'S', 'T': 'T', 'P': 'P', 'B': '=', 'j': 'j', 'v': 'v'}


def floor_bg(x, y):
    """floor colour under an object: nearest d or w"""
    for r in range(1, 4):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W and M[yy][xx] in 'dw':
                    return COL[M[yy][xx]]
    return COL['w']


def mosaic(grid, s, legend_floor=None):
    h, w = len(grid), max(len(r) for r in grid)
    im = Image.new('RGB', ((w + 1) * s, (h + 1) * s), 'white'); d = ImageDraw.Draw(im)
    f = F(int(s * 0.6)); fs = F(int(s * 0.38))
    for y, r in enumerate(grid):
        for x, ch in enumerate(r):
            X, Y = (x + 1) * s, (y + 1) * s
            if legend_floor is not None and ch == '.':
                col = legend_floor
            elif ch in COL:
                col = COL[ch]
            else:
                col = (255, 0, 255)
            if ch in LETTER and ch not in 'BjvnrDZ^':
                d.rectangle([X, Y, X + s - 1, Y + s - 1], fill=legend_floor or floor_bg(x, y))
                d.rectangle([X + 3, Y + 3, X + s - 4, Y + s - 4], fill=col)
            else:
                d.rectangle([X, Y, X + s - 1, Y + s - 1], fill=col)
            if ch in LETTER:
                tc = (255, 255, 255) if ch in 'ZnD^BTE' else (0, 0, 0)
                d.text((X + s / 2, Y + s / 2), LETTER[ch], fill=tc, font=f, anchor='mm')
    for x in range(w):
        if x % 5 == 0:
            d.text(((x + 1) * s + s / 2, s / 2), str(x), fill=(0, 0, 200), font=fs, anchor='mm')
    for y in range(h):
        if y % 5 == 0:
            d.text((s / 2, (y + 1) * s + s / 2), str(y), fill=(0, 0, 200), font=fs, anchor='mm')
    for k in range(0, w + 1, 5):
        d.line([((k + 1) * s, s), ((k + 1) * s, (h + 1) * s)], fill=(0, 160, 255), width=1)
    for k in range(0, h + 1, 5):
        d.line([(s, (k + 1) * s), ((w + 1) * s, (k + 1) * s)], fill=(0, 160, 255), width=1)
    return im


def photo_overlay():
    im = Image.open(ROOT / 'docs/palais-2/carte.jpg').convert('RGB'); d = ImageDraw.Draw(im)
    for (x, y), c in C.items():
        if 0 <= x < W and 0 <= y < H:
            d.polygon([tuple(p) for p in c['p']], outline=(0, 230, 255))
    f = F(18)
    for (x, y), c in C.items():
        if 0 <= x < W and 0 <= y < H and (x % 5 == 0 and y == 0 or y % 5 == 0 and x == 0):
            cx, cy = c['c']
            d.text((cx, cy), str(x if y == 0 else y), fill=(0, 0, 220), font=f, anchor='mm')
    fb = F(44)
    for n, cells in DOUBTS.items():
        groups = []          # cells far apart get their own number label
        for (x, y) in cells:
            p = C[(x, y)]['p']
            d.polygon([tuple(q) for q in p], outline=(255, 230, 0), width=5)
            for g in groups:
                if any(abs(x - a) + abs(y - b) <= 4 for a, b in g):
                    g.append((x, y)); break
            else:
                groups.append([(x, y)])
        for g in groups:
            pts = np.array([q for c in g for q in C[c]['p']]); cx, cy = pts.mean(axis=0)
            tx, ty = cx + 40, cy - 40
            box = d.textbbox((tx, ty), str(n), font=fb, anchor='mm')
            d.rectangle([box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4], fill=(255, 255, 0), outline=(0, 0, 0), width=3)
            d.text((tx, ty), str(n), fill=(200, 0, 0), font=fb, anchor='mm')
    return im


if __name__ == '__main__':
    ph = photo_overlay()
    ph.quantize(128).save(OUT / 'controle-transcription.png', optimize=True)
    mo = mosaic(M, 30)
    # photo crop of the map, scaled to the mosaic height
    pts = np.array([C[(x, y)]['p'] for x in range(W) for y in range(H) if (x, y) in C]).reshape(-1, 2)
    x0, y0 = pts.min(axis=0).astype(int); x1, y1 = pts.max(axis=0).astype(int)
    crop = ph.crop((max(0, x0), max(0, y0), min(ph.width, x1), min(ph.height, y1)))
    crop = crop.resize((int(crop.width * mo.height / crop.height), mo.height))
    both = Image.new('RGB', (crop.width + mo.width + 20, mo.height), 'white')
    both.paste(crop, (0, 0)); both.paste(mo, (crop.width + 20, 0))
    both.quantize(128).save(OUT / 'comparaison.png', optimize=True)
    floors = []
    for name, col in (('etage-1.txt', (250, 250, 250)), ('etage-m1.txt', (140, 80, 40))):
        g = [l[3:] for l in open(HERE / name, encoding='utf-8').read().splitlines() if l[2:3] == '|']
        g = [r.ljust(W) for r in g]
        floors.append(mosaic(g, 22, legend_floor=col))
    e = Image.new('RGB', (floors[0].width * 2 + 20, floors[0].height + 40), 'white'); d = ImageDraw.Draw(e)
    for k, (im, t) in enumerate(zip(floors, ('Étage 1 (blanc, en haut) : etage-1.txt', 'Étage -1 (marron, sous-sol) : etage-m1.txt'))):
        e.paste(im, (k * (im.width + 20), 40)); d.text((k * (im.width + 20) + 30, 8), t, fill=(0, 0, 0), font=F(22))
    e.save(OUT / 'etages.png')
    print('ok')
