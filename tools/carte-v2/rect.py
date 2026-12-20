"""Render cells.json as a rectified mosaic (one square per cell), with
grid indices, to compare with the photo. Usage: rect.py cells.json out.png [i0 i1 j0 j1]"""
import json, sys
from PIL import Image, ImageDraw
C = json.load(open(sys.argv[1]))
I = sorted({c['i'] for c in C}); J = sorted({c['j'] for c in C})
if len(sys.argv) > 3:
    i0, i1, j0, j1 = map(int, sys.argv[3:7])
    I = [i for i in I if i0 <= i <= i1]; J = [j for j in J if j0 <= j <= j1]
s = 26
im = Image.new('RGB', ((len(I) + 1) * s, (len(J) + 1) * s), 'white'); d = ImageDraw.Draw(im)
for c in C:
    if c['i'] not in I or c['j'] not in J: continue
    x = (c['i'] - I[0] + 1) * s; y = (c['j'] - J[0] + 1) * s
    d.rectangle([x, y, x + s - 2, y + s - 2], fill=tuple(int(v) for v in c['rgb']))
    if c['ink'] > 0.04: d.rectangle([x + 9, y + 9, x + 15, y + 15], fill=(0, 0, 0))
for i in I: d.text(((i - I[0] + 1) * s + 3, 6), str(i), fill=(0, 0, 0))
for j in J: d.text((2, (j - J[0] + 1) * s + 8), str(j), fill=(0, 0, 0))
im.save(sys.argv[2])
