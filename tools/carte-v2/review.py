"""Review tiles: photo + grid + final coordinates + current master char.
Usage: review.py cells.json master.txt outprefix [x0 x1 y0 y1]  (final coords)"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
I0, J0 = -16, -15
C = {(c['i'] - I0, c['j'] - J0): c for c in json.load(open(sys.argv[1]))}
M = [l.rstrip('\n') for l in open(sys.argv[2])]
pre = sys.argv[3]
im = Image.open('docs/carte-v2.jpg').convert('RGB')
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
except Exception:
    font = None

def tile(x0, x1, y0, y1, name, sc=3):
    pts = np.array([C[(x, y)]['p'] for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]).reshape(-1, 2)
    bx0, by0 = pts.min(axis=0).astype(int) - 4; bx1, by1 = pts.max(axis=0).astype(int) + 4
    t = im.crop((bx0, by0, bx1, by1)).resize(((bx1 - bx0) * sc, (by1 - by0) * sc), Image.LANCZOS)
    d = ImageDraw.Draw(t)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = (np.array(C[(x, y)]['p']) - [bx0, by0]) * sc
            d.polygon([tuple(q) for q in p], outline=(0, 255, 255))
            ch = M[y][x] if y < len(M) and x < len(M[y]) else '?'
            q = p[0] + 2
            d.rectangle([q[0], q[1], q[0] + 9, q[1] + 12], fill=(255, 255, 255))
            d.text((q[0] + 1, q[1]), ch, fill=(200, 0, 0), font=font)
    for x in range(x0, x1 + 1):
        p = (np.array(C[(x, y0)]['p']) - [bx0, by0]) * sc
        d.text((p[0][0] + 14, p[0][1] + 1), str(x), fill=(0, 0, 255), font=font)
    for y in range(y0, y1 + 1):
        p = (np.array(C[(x0, y)]['p']) - [bx0, by0]) * sc
        d.text((p[0][0] + 2, p[0][1] + 16), str(y), fill=(0, 0, 255), font=font)
    t.save(f'{pre}{name}.png')

if __name__ == '__main__':
    if len(sys.argv) > 4:
        x0, x1, y0, y1 = map(int, sys.argv[4:8]); tile(x0, x1, y0, y1, f'{x0}_{y0}')
    else:
        for x0 in range(0, 41, 11):
            for y0 in range(0, 30, 8):
                tile(x0, min(x0 + 10, 40), y0, min(y0 + 7, 29), f'{x0}_{y0}')
