"""Logical playability check of the palais 2 drafts (tools/carte-p2/etage-*.txt),
with the new characters proposed in docs/palais-2/TRANSCRIPTION.md
(check_level.py does not know them yet).

Walk from the start, follow ladders (H, same cell on both floors) and the hole
(D on floor 1 -> landing cell on -1), pick keys, open the padlock (r, small key)
and black doors (n, big key) until nothing changes. Yellow (j) and violet (v)
doors, traps (^), pots and scorpions are considered passable.
Usage: check_p2.py [dir]
"""
import sys, pathlib
from collections import deque

D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
FILES = {'-1': 'etage-m1.txt', '1': 'etage-1.txt'}
START = ('1', 40, 4)
HOLE_TO = ('-1', 40, 22)          # PROPOSITION: where the hole drops the hero
ITEMS = {('-1', 15, 1): 'grande-cle', ('-1', 32, 32): 'petite-cle', ('1', 37, 3): 'morceau-coeur'}
PASS = set('.EHvj^*DVSP')         # P: pots break; V/S: scorpions die


def load(p):
    g = {}
    for line in p.read_text(encoding='utf-8').splitlines():
        if '|' in line[:4]:
            y = int(line[:2]); row = line[3:]
            for x, c in enumerate(row):
                g[(x, y)] = c
    return g


G = {f: load(D / n) for f, n in FILES.items()}


def walk(opened):
    seen = {START}; q = deque([START]); hits = {}
    while q:
        f, x, y = q.popleft()
        c = G[f].get((x, y), ' ')
        nxt = []
        if c == 'H':
            nxt.append(('1' if f == '-1' else '-1', x, y))
        if c == 'D':
            nxt.append(HOLE_TO)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt.append((f, x + dx, y + dy))
        for n in nxt:
            if n in seen:
                continue
            cc = G[n[0]].get((n[1], n[2]), ' ')
            if cc in PASS or n in opened:
                seen.add(n); q.append(n)
            elif cc in 'rnZT':
                hits.setdefault(cc, set()).add(n)
    return seen, hits


opened = set(); small = big = 0; used_small = 0; log = []
while True:
    seen, hits = walk(opened)
    keys = [ITEMS[k] for k in ITEMS if k in seen]
    small = keys.count('petite-cle'); big = 'grande-cle' in keys
    changed = False
    for d in sorted(hits.get('r', ())):
        if used_small < small:
            opened.add(d); used_small += 1; changed = True; log.append(f'cadenas {d} ouvert (petite clé)')
    if big:
        for d in sorted(hits.get('n', ())):
            if d not in opened:
                opened.add(d); changed = True; log.append(f'porte noire {d} ouverte (grande clé)')
    if not changed:
        break

print('\n'.join(log))
print('objets atteints :', sorted(ITEMS[k] for k in ITEMS if k in seen))
print('roi scorpion atteint :', bool(hits.get('Z')))
alln = {(f, x, y) for f in G for (x, y), c in G[f].items() if c == 'n'}
print('portes noires jamais touchées :', sorted(alln - opened))
for f in G:
    floor = {(x, y) for (x, y), c in G[f].items() if c in PASS}
    lost = sorted(p for p in floor if (f, *p) not in seen)
    print(f'étage {f} : {len(floor)} cases marchables, {len(lost)} inatteignables', lost[:40])
