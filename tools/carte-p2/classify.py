"""First automatic guess of each cell's class from its colour (cells.json),
palais 2 palette. Writes the raw master (photo classes, see LEGEND) for the map
window; master.txt is then corrected by hand (it is the reference).
Usage: classify.py cells.json out.txt
"""
import json, sys, colorsys

I0, I1, J0, J1 = -34, 19, -21, 17   # map window in grid indices (x = i - I0, y = j - J0)
LEGEND = """
' ' paper outside   w white floor (etage 1)   d brown floor (-1)   # grey wall
B blue (passage / entrance)   P red pot   T dark green turret   g light green scorpion
p pink scorpion   n black (door / trap / hole)   v violet door   j yellow door   ? unknown
"""

def cls(c):
    r, g, b = [v / 255 for v in c['rgb']]
    h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    ink = c['blk']
    if 8 <= h < 40 and s > 0.45 and v > 0.2 and ink < 0.4: return 'd'
    if ink > 0.4: return 'n'
    if v < 0.3 and s < 0.5: return 'n'
    if 200 < h < 250 and s > 0.4: return 'B'
    if 100 < h < 160 and s > 0.35: return 'T' if v < 0.6 else 'g'
    if 70 < h <= 100 and s > 0.3: return 'g'
    if 270 < h < 300 and s > 0.4: return 'v'
    if (300 <= h < 345) and s > 0.45: return 'p'
    if 40 < h < 65 and s > 0.35 and v > 0.6: return 'j'
    if (h < 12 or h >= 345) and s > 0.6 and v > 0.6: return 'P'
    if s < 0.16 or (s < 0.3 and 250 < h < 345): return 'w' if v > 0.72 else '#'
    if s < 0.36 and v > 0.5: return 'w' if v > 0.75 else '#'
    if 8 <= h < 40 and s > 0.4: return 'd'
    return '?'

if __name__ == '__main__':
    C = {(c['i'], c['j']): c for c in json.load(open(sys.argv[1]))}
    rows = []
    for j in range(J0, J1 + 1):
        rows.append(''.join(cls(C[(i, j)]) if (i, j) in C else ' ' for i in range(I0, I1 + 1)))
    open(sys.argv[2], 'w').write('\n'.join(rows) + '\n')
    print('   ' + ''.join(str(x // 10) if x % 10 == 0 else ' ' for x in range(I1 - I0 + 1)))
    print('   ' + ''.join(str(x % 10) for x in range(I1 - I0 + 1)))
    for n, r in enumerate(rows): print('%02d|%s' % (n, r))
