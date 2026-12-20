"""Review tiles: photo + calibrated grid + final coordinates (+ master char).
Usage: review.py cells.json master.txt|- outprefix [x0 x1 y0 y1]  (final coords)"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
I0, J0 = -34, -21
C = {(c['i'] - I0, c['j'] - J0): c for c in json.load(open(sys.argv[1]))}
M = [l.rstrip('\n') for l in open(sys.argv[2])] if sys.argv[2] != '-' else []
pre = sys.argv[3]
im = Image.open('docs/palais-2/carte.jpg').convert('RGB')
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)

def tile(x0, x1, y0, y1, name, sc=2):
    keys = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if (x, y) in C]
    pts = np.array([C[k]['p'] for k in keys]).reshape(-1, 2)
    bx0, by0 = pts.min(axis=0).astype(int) - 4; bx1, by1 = pts.max(axis=0).astype(int) + 4
    t = im.crop((bx0, by0, bx1, by1)).resize(((bx1 - bx0) * sc, (by1 - by0) * sc), Image.LANCZOS)
    d = ImageDraw.Draw(t)
    for (x, y) in keys:
        p = (np.array(C[(x, y)]['p']) - [bx0, by0]) * sc
        d.polygon([tuple(q) for q in p], outline=(0, 255, 255))
        q = p[0] + 2
        if M:
            ch = M[y][x] if y < len(M) and x < len(M[y]) else '?'
            d.rectangle([q[0], q[1], q[0] + 10, q[1] + 14], fill=(255, 255, 255))
            d.text((q[0] + 1, q[1]), ch, fill=(200, 0, 0), font=font)
        if y == y0 or x == x0:
            d.text((q[0] + 14, q[1] + 18), f'{x},{y}', fill=(0, 0, 255), font=font)
    t.save(f'{pre}{name}.png')

if __name__ == '__main__':
    if len(sys.argv) > 4:
        x0, x1, y0, y1 = map(int, sys.argv[4:8]); tile(x0, x1, y0, y1, f'{x0}_{y0}')
    else:
        for x0 in range(0, 54, 14):
            for y0 in range(0, 37, 10):
                tile(x0, min(x0 + 13, 53), y0, min(y0 + 9, 36), f'{x0}_{y0}')
