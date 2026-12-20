"""Track the printed grid lines of docs/palais-2/carte.jpg.

The photo is folded (vertical fold near x=1105) so lines are not straight:
each line is followed step by step from a seed column/row, snapping to the
nearest local darkness peak. Result: grid.json with
  h[j] = y of horizontal line j sampled at xs,
  v[i] = x of vertical line i sampled at ys.
Usage: track.py grid.json
"""
import json, sys
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d, median_filter
from scipy.signal import find_peaks, savgol_filter

SRC = 'docs/palais-2/carte.jpg'
X0, X1, Y0, Y1 = 80, 2150, 230, 1640   # region of the map
STEP, HALF, TOL = 12, 22, 7

im = np.asarray(Image.open(SRC).convert('RGB')).astype(float)
g = im.mean(axis=2)

def response(axis):
    a = np.roll(g, 4, axis=axis); b = np.roll(g, -4, axis=axis)
    return np.clip((a + b) / 2 - g, 0, 40)

def peaks_at(resp, pos, along):
    # along=0: horizontal lines, profile over y at column pos
    prof = resp[:, pos-HALF:pos+HALF].mean(axis=1) if along == 0 else resp[pos-HALF:pos+HALF, :].mean(axis=0)
    prof = prof - uniform_filter1d(prof, 41)
    pk, _ = find_peaks(prof, distance=24, prominence=0.4)
    return pk.astype(float)

def seed_index(pk, lo, hi, center):
    pk = pk[(pk > lo) & (pk < hi)]
    s = int(np.argmin(abs(pk - center)))
    out = {0: pk[s]}
    for dirn in (1, -1):
        last, per, k = pk[s], 37.0, 0
        while lo < last + dirn * per < hi:
            exp = last + dirn * per; k += dirn
            c = pk[abs(pk - exp) < 0.3 * per]
            if len(c):
                x = c[np.argmin(abs(c - exp))]; per = 0.7 * per + 0.3 * abs(x - last); last = x
            else:
                last = exp
            out[k] = last
    return out

def track(resp, along, seed_pos, lo, hi, center, span):
    positions = np.arange(span[0], span[1] + 1, STEP)
    si = int(np.argmin(abs(positions - seed_pos)))
    seeds = seed_index(peaks_at(resp, positions[si], along), lo, hi, center)
    lines = {k: {positions[si]: v} for k, v in seeds.items()}
    hits = {k: 0 for k in seeds}
    for dirn in (1, -1):
        cur = dict(seeds)
        rng = range(si + dirn, len(positions) if dirn > 0 else -1, dirn)
        for n in rng:
            pk = peaks_at(resp, positions[n], along)
            ks = sorted(cur); P = np.array([cur[k] for k in ks])
            # match each line to nearest peak, then fit a smooth common motion
            m = []
            for a in P:
                d = abs(pk - a)
                m.append(pk[np.argmin(d)] - a if len(pk) and d.min() < TOL else np.nan)
            m = np.array(m); ok = ~np.isnan(m)
            coef = np.zeros(3)
            if ok.sum() >= 6:
                for _ in range(3):
                    coef = np.polyfit(P[ok], m[ok], 2)
                    r = abs(np.polyval(coef, P) - m)
                    ok = ok & (r < 2.5)
                    if ok.sum() < 6: break
            pred = P + np.polyval(coef, P)
            for k, a, pr in zip(ks, P, pred):
                d = abs(pk - pr) if len(pk) else np.array([99])
                if d.min() < 3.5:
                    y = pk[np.argmin(d)]; hits[k] += 1
                else:
                    y = pr
                lines[k][positions[n]] = y; cur[k] = y
    out = {}
    for k, d in lines.items():
        arr = np.array([d[p] for p in positions])
        arr = median_filter(arr, 5, mode='nearest')
        arr = savgol_filter(arr, 7, 2)
        out[k] = arr
    return positions, out, hits

def main_track():
    rh, rv = response(0), response(1)
    xs, H, hh = track(rh, 0, 160, Y0, Y1, 900, (X0, X1))
    ys, V, hv = track(rv, 1, 450, X0, X1, 1400, (Y0, Y1))
    json.dump({'xs': xs.tolist(), 'ys': ys.tolist(),
               'h': {k: v.tolist() for k, v in H.items()},
               'v': {k: v.tolist() for k, v in V.items()},
               'hits_h': hh, 'hits_v': hv}, open(sys.argv[1], 'w'))
    print('h', sorted(H), '\nv', sorted(V))
    print('hits h', hh, '\nhits v', hv)


def refine(resp, pos, lines, along, win=3, rad=11):
    """Re-snap each line locally: average the response along the current
    curve over `win` samples, find the best offset in [-rad, rad]."""
    from scipy.ndimage import map_coordinates
    out = {}
    offs = np.arange(-rad, rad + 1)
    for k, arr in lines.items():
        arr = np.array(arr)
        corr = np.full(len(pos), np.nan)
        for n in range(len(pos)):
            sl = slice(max(0, n - win), min(len(pos), n + win + 1))
            P = np.repeat(np.arange(pos[sl][0], pos[sl][-1] + 1), 1).astype(float)
            L = np.interp(P, pos[sl], arr[sl])
            prof = []
            for d in offs:
                if along == 0:   # horizontal line: y = L(x)
                    v = map_coordinates(resp, [L + d, P], order=1)
                else:            # vertical line: x = L(y)
                    v = map_coordinates(resp, [P, L + d], order=1)
                prof.append(v.mean())
            prof = np.array(prof)
            b = int(np.argmax(prof))
            if 1 <= b < len(offs) - 1 and prof[b] - np.median(prof) > 1.0:
                corr[n] = offs[b]
        ok = ~np.isnan(corr)
        if ok.sum() < 3:
            out[k] = arr; continue
        c = np.interp(np.arange(len(pos)), np.where(ok)[0], corr[ok])
        c = median_filter(c, 7, mode='nearest')
        c = savgol_filter(c, 9, 2)
        out[k] = arr + c
    return out


def main_refine(path, rounds=3):
    G = json.load(open(path))
    rh, rv = response(0), response(1)
    xs, ys = np.array(G['xs']), np.array(G['ys'])
    for _ in range(rounds):
        G['h'] = {k: v.tolist() for k, v in refine(rh, xs, G['h'], 0).items()}
        G['v'] = {k: v.tolist() for k, v in refine(rv, ys, G['v'], 1).items()}
    json.dump(G, open(path, 'w'))


if __name__ == '__main__':
    main_track()
    main_refine(sys.argv[1])
