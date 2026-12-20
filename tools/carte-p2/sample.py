"""Sample every grid cell of docs/palais-2/carte.jpg using grid.json.

For each cell: median colour of the non-ink pixels, fraction of ink (very
dark) pixels, centre and corners in photo pixels. Output cells.json.
Usage: sample.py grid.json cells.json
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw

G = json.load(open(sys.argv[1]))
xs, ys = np.array(G['xs']), np.array(G['ys'])
H = {int(k): np.array(v) for k, v in G['h'].items()}
V = {int(k): np.array(v) for k, v in G['v'].items()}
im = np.asarray(Image.open('docs/palais-2/carte.jpg').convert('RGB')).astype(float)

def corner(i, j):
    x = np.interp(800, ys, V[i]); y = np.interp(x, xs, H[j])
    for _ in range(5):
        x = np.interp(y, ys, V[i]); y = np.interp(x, xs, H[j])
    return x, y

def cells():
    I = sorted(V); J = sorted(H)
    C = {(i, j): corner(i, j) for i in I for j in J}
    out = []
    for i in I[:-1]:
        for j in J[:-1]:
            p = np.array([C[(i, j)], C[(i + 1, j)], C[(i + 1, j + 1)], C[(i, j + 1)]])
            c = p.mean(axis=0)
            # inner quad, shrink towards centre
            q = c + 0.62 * (p - c)
            x0, y0 = q.min(axis=0).astype(int); x1, y1 = q.max(axis=0).astype(int)
            if x0 < 0 or y0 < 0 or x1 >= im.shape[1] or y1 >= im.shape[0]: continue
            patch = im[y0:y1 + 1, x0:x1 + 1].reshape(-1, 3)
            lum = patch.mean(axis=1)
            ink = lum < 70
            col = np.median(patch[~ink], axis=0) if (~ink).sum() > 10 else np.median(patch, axis=0)
            # ink in the very centre (symbols) vs anywhere
            out.append({'i': i, 'j': j, 'c': c.round(1).tolist(), 'p': p.round(1).tolist(),
                        'rgb': col.round().tolist(), 'ink': round(float(ink.mean()), 3),
                        'blk': round(float((patch.max(axis=1) < 75).mean()), 3)})
    return out

if __name__ == '__main__':
    res = cells()
    json.dump(res, open(sys.argv[2], 'w'))
    print(len(res))
