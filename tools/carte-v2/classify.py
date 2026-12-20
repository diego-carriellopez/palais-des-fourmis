"""First automatic guess of each cell's class from its colour (cells.json).

Writes a 'master' grid text (one char per cell, photo classes, see
MASTER_LEGEND) restricted to the map window. The result is then corrected
by hand (master.txt is the reference, not this script's output).
Usage: classify.py cells.json out.txt
"""
import json, sys, colorsys

I0, I1, J0, J1 = -16, 24, -15, 14   # map window in grid indices
MASTER_LEGEND = """
' ' paper/outside   # wall   d floor -1   o floor RC   y floor 1   l floor 2
t tapis   @ pink stair   H ladder (light violet)   v closing door (violet)
b blue block   C chest   O orb   T turret   G push block
2 young ant   3 teen ant   5 adult ant   R queen   K king   P pot
E entrance   n black door   r red door   s secret passage   ? unknown
"""

def cls(c):
    r, g, b = [v / 255 for v in c['rgb']]
    h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    ink = c['ink']
    if ink > 0.7: return 'n'
    if s < 0.22: return ' ' if v > 0.72 else '#'
    if 190 < h < 260 and s > 0.4: return 'C' if ink > 0.35 else 'b'
    if 130 < h < 175 and s > 0.4: return 'T'
    if 95 <= h <= 130 and s > 0.3: return 'G'
    if 65 < h < 100 and s < 0.5 and v > 0.65: return '2'
    if 48 < h <= 65: return 't'
    if 265 < h < 325 and s > 0.35: return 'H' if (r - b) * 255 > 10 else 'v'
    if (325 <= h < 352) and v > 0.75: return '@'
    if (h < 13 or h >= 352) and s > 0.55: return '3' if ink > 0.05 else 'r'
    if 15 < h < 30 and s < 0.55 and v > 0.8: return 'l'
    if h >= 30 and v > 0.7: return 'y'
    if v >= 0.66: return 'o'
    return 'd'

if __name__ == '__main__':
    C = {(c['i'], c['j']): c for c in json.load(open(sys.argv[1]))}
    rows = []
    for j in range(J0, J1 + 1):
        rows.append(''.join(cls(C[(i, j)]) for i in range(I0, I1 + 1)))
    open(sys.argv[2], 'w').write('\n'.join(rows) + '\n')
    hdr = '   ' + ''.join(str((i - I0) % 10) for i in range(I0, I1 + 1))
    print(hdr)
    for n, r in enumerate(rows): print('%02d|%s' % (n, r))
