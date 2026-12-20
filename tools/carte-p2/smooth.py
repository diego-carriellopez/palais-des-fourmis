"""Replace the tracked lines of grid.json by a smooth model.

track.py snaps well where the paper is visible (white or grey cells) but wanders
inside the painted brown areas, where the printed lines are hidden. Here every
vertical line sample (i, y) -> x and horizontal sample (j, x) -> y taken on
unpainted paper (low saturation) is kept, and a 2D polynomial x = Fv(i, y),
y = Fh(j, x) is fitted with outlier rejection. Lines are then resampled.
Usage: smooth.py grid.json [deg]
"""
import json, sys
import numpy as np
from PIL import Image

SRC = 'docs/palais-2/carte.jpg'
G = json.load(open(sys.argv[1]))
DEG = int(sys.argv[2]) if len(sys.argv) > 2 else 4
im = np.asarray(Image.open(SRC).convert('RGB')).astype(float)
mx, mn = im.max(axis=2), im.min(axis=2)
sat = (mx - mn) / np.maximum(mx, 1)
paper = (sat < 0.28) & (mx > 110)
from scipy.ndimage import uniform_filter
paperf = uniform_filter(paper.astype(float), 15) > 0.8
xs, ys = np.array(G['xs']), np.array(G['ys'])


def design(a, b, deg):
    a = (a - 0) / 30.0; b = (b - 1000) / 800.0
    return np.stack([a ** p * b ** q for p in range(deg + 1) for q in range(deg + 1)], axis=1)


def fit(lines, pos, vertical):
    A, B, T = [], [], []
    for k, arr in lines.items():
        for p, v in zip(pos, arr):
            x, y = (v, p) if vertical else (p, v)
            xi, yi = int(round(x)), int(round(y))
            if 0 <= xi < im.shape[1] and 0 <= yi < im.shape[0] and paperf[yi, xi]:
                A.append(int(k)); B.append(p); T.append(v)
    A, B, T = map(np.array, (A, B, T))
    ok = np.ones(len(T), bool)
    for _ in range(6):
        M = design(A[ok], B[ok], DEG)
        coef, *_ = np.linalg.lstsq(M, T[ok], rcond=None)
        r = design(A, B, DEG) @ coef - T
        s = np.median(abs(r[ok])) * 1.4826 + 0.3
        ok = abs(r) < 3 * s
    print('vertical' if vertical else 'horizontal', 'samples', len(T), 'kept', ok.sum(),
          'rms %.2f px' % np.sqrt((r[ok] ** 2).mean()))
    return coef


cv = fit(G['v'], ys, True)
ch = fit(G['h'], xs, False)
G['v'] = {k: (design(np.full(len(ys), int(k)), ys, DEG) @ cv).tolist() for k in G['v']}
hk = sorted(int(k) for k in G['h'])
hk = list(range(hk[0] - 2, hk[0])) + hk   # two extrapolated rows on top (key above the lock)
G['h'] = {str(k): (design(np.full(len(xs), k), xs, DEG) @ ch).tolist() for k in hk}
json.dump(G, open(sys.argv[1].replace('.json', '-smooth.json'), 'w'))
