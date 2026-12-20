"""Split tools/carte-v2/master.txt (photo classes, one char per cell) into the
v2 floor files of data/palais-1/ (etage-m1/rc/1/2.txt).

- floor colours: d=-1, o=RC, y=1, l=2 (t = tapis, takes its neighbours' floor)
- any other cell (object, door, entrance, chest...) takes the floor of the
  nearest floor-coloured cell (breadth-first through non-wall cells), unless
  listed in OVERRIDE
- stairs/ladders are written on the two floors given in LINKS
- a wall (#, s) is written on every floor that has a cell among its 8 neighbours
- on each floor, an empty cell touching that floor becomes a wall '#'
Usage: split.py [master.txt] [outdir]
"""
import sys, pathlib
from collections import deque

HERE = pathlib.Path(__file__).resolve().parent
MASTER = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'master.txt'
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent.parent / 'data/palais-1'

FLOOR_OF = {'d': '-1', 'o': 'RC', 'y': '1', 'l': '2'}
FILES = {'-1': 'etage-m1.txt', 'RC': 'etage-rc.txt', '1': 'etage-1.txt', '2': 'etage-2.txt'}
# master char -> char written in the floor file
OUTCH = {'d': '.', 'o': '.', 'y': '.', 'l': '.', 't': 't', 'b': 'b', 'v': 'v', 'r': 'r',
         'n': 'n', 'E': 'E', 's': 's', '#': '#', '@': '@', 'H': 'H',
         'P': 'P', 'C': 'C', 'T': 'T', 'G': 'G', 'O': 'O', 'M': 'M',
         '2': '2', '3': '3', '5': '5', 'R': 'R', 'K': 'K'}
# (x, y): (kind, floor A, floor B)  -- see docs/TRANSCRIPTION.md
LINKS = {
    (30, 3): ('escalier', '1', '2'),     # escalier 1 (chemin du roi)
    (10, 21): ('escalier', 'RC', '-1'),  # escalier 2
    (8, 24): ('escalier', '1', 'RC'),    # escalier 3
    (8, 27): ('escalier', '1', 'RC'),    # escalier 4
    (27, 18): ('escalier', 'RC', '1'),   # escalier 5
    (14, 16): ('echelle', '-1', 'RC'),   # échelle à confirmer
    (32, 17): ('echelle', '1', 'RC'),    # échelle à confirmer
    (27, 21): ('echelle', 'RC', '1'),    # échelle à confirmer
}
OVERRIDE = {}   # (x, y): floor, for cells whose nearest floor is wrong


def load(path):
    rows = path.read_text(encoding='utf-8').split('\n')
    rows = [r for r in rows]
    while rows and not rows[-1].strip():
        rows.pop()
    W = max(len(r) for r in rows)
    return [r.ljust(W) for r in rows], W, len(rows)


def assign(M, W, H):
    fl = {}
    q = deque()
    for y in range(H):
        for x in range(W):
            if M[y][x] in FLOOR_OF:
                fl[(x, y)] = FLOOR_OF[M[y][x]]; q.append((x, y))
    # breadth-first through every non-wall, non-void, non-link cell
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if not (0 <= n[0] < W and 0 <= n[1] < H) or n in fl or n in LINKS:
                continue
            if M[n[1]][n[0]] in '# s':
                continue
            fl[n] = fl[(x, y)]; q.append(n)
    fl.update(OVERRIDE)
    return fl


def split(M, W, H):
    fl = assign(M, W, H)
    G = {f: [[' '] * W for _ in range(H)] for f in FILES}
    unassigned = []
    for y in range(H):
        for x in range(W):
            ch = M[y][x]
            if ch in ' #s':
                continue
            if (x, y) in LINKS:
                k, a, b = LINKS[(x, y)]
                assert ch == ('@' if k == 'escalier' else 'H'), (x, y, ch)
                G[a][y][x] = G[b][y][x] = ch
                continue
            f = fl.get((x, y))
            if f is None:
                unassigned.append((x, y, ch)); continue
            G[f][y][x] = OUTCH[ch]
    for f, g in G.items():
        occupied = {(x, y) for y in range(H) for x in range(W) if g[y][x] != ' '}
        for y in range(H):
            for x in range(W):
                if M[y][x] not in '#s' and g[y][x] == ' ' or g[y][x] != ' ':
                    continue
                if any((x + dx, y + dy) in occupied for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    g[y][x] = M[y][x]
                    # a secret passage only exists on a floor it actually opens onto
                    if M[y][x] == 's' and not any(
                            (x + dx, y + dy) in occupied and g[y + dy][x + dx] not in '#s@H'
                            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        g[y][x] = '#'
        # empty cells touching this floor become walls
        occ2 = {(x, y) for y in range(H) for x in range(W) if g[y][x] not in ' #s'}
        for y in range(H):
            for x in range(W):
                if g[y][x] == ' ' and any((x + dx, y + dy) in occ2 for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    g[y][x] = '#'
    return G, fl, unassigned


def write(G, W, H, out):
    out.mkdir(parents=True, exist_ok=True)
    ruler = '   ' + ''.join(str(x % 10) for x in range(W))
    tens = '   ' + ''.join(str(x // 10) if x % 10 == 0 else ' ' for x in range(W))
    for f, g in G.items():
        lines = [tens.rstrip(), ruler] + ['%02d|%s' % (y, ''.join(g[y]).rstrip()) for y in range(H)]
        (out / FILES[f]).write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    M, W, H = load(MASTER)
    G, fl, un = split(M, W, H)
    if un:
        print('cases sans étage :', un)
    write(G, W, H, OUT)
    for f, g in G.items():
        n = sum(c not in ' #' for r in g for c in r)
        print(f, FILES[f], 'cases non-mur :', n)
