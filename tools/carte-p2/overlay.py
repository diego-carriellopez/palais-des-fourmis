"""Draw tracked grid lines (grid.json) on the photo; writes zoomed tiles.
Usage: overlay.py grid.json outprefix"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
G = json.load(open(sys.argv[1])); pre = sys.argv[2]
im = Image.open('docs/palais-2/carte.jpg').convert('RGB'); d = ImageDraw.Draw(im)
xs, ys = G['xs'], G['ys']
for k, arr in G['h'].items():
    d.line(list(zip(xs, arr)), fill=(255, 0, 255), width=1)
for k, arr in G['v'].items():
    d.line(list(zip(arr, ys)), fill=(0, 200, 255), width=1)
lab = G.get('labels')
if lab:
    for (x, y, t) in lab: d.text((x - 6, y - 5), t, fill=(0, 0, 0))
im.save(pre + '-full.png')
tiles = [(300, 340, 800, 760), (760, 340, 1260, 760), (1200, 340, 1700, 760),
         (300, 720, 800, 1140), (760, 720, 1260, 1140), (1200, 720, 1700, 1140),
         (300, 1100, 800, 1560), (760, 1100, 1260, 1560), (1200, 1100, 1700, 1560)]
for n, t in enumerate(tiles):
    c = im.crop(t); c = c.resize((c.width * 2, c.height * 2)); c.save(f'{pre}-{n}.png')
