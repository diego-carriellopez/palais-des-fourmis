#!/usr/bin/env python3
"""Check a level (v2 folder, or v1 .json converted to v2).

Usage : python3 tools/check_level.py data/palais-1/
Exit code 1 if there is at least one blocking error.

Checks (docs/ARCHITECTURE.md): shape, objets.txt, links, and reachability with keys
from the start ("depart" line of objets.txt). Blue blocks, green blocks and violet doors are taken as passable:
the push / switch puzzles are NOT solved here.
Palais 2: yellow doors (j) are passable (they open once their room is cleared: warning if the room has
no enemy), traps (^) are passable, a hole (D) only leads to its « lien trou » landing (one-way), and from
every landing there must be a way back to the start (with no key in hand).
"""
import pathlib
import sys
from collections import deque

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from level_v2 import BIG, load, where, yellow_doors  # noqa: E402

BLOCKING = set("# rn")          # walls, void, locked doors (until opened); 's' (secret passage) is passable
SOLID_OBJ = {"coffre", "tourelle", "orbe"}   # reached from a neighbour, not walked through
KEY_DOOR = {"petite-cle": "r", "grande-cle": "n"}
DOOR_NAME = {"r": "porte rouge", "n": "porte noire"}


def check(lvl, probs=None):
    probs = list(probs or [])
    err = lambda m: probs.append(("erreur", m))
    warn = lambda m: probs.append(("avertissement", m))
    W, H, floors = lvl["w"], lvl["h"], lvl["floors"]
    auto = lvl.get("auto")

    # links: every @ / H has exactly one link
    linked = {}
    for l in lvl["links"]:
        for a, b in ((l["a"], l["b"]), (l["b"], l["a"])):
            ka = (a["f"], a["x"], a["y"])
            if ka in linked:
                err(f"{where(*ka)} : escalier ou échelle relié deux fois")
            linked[ka] = (b["f"], b["x"], b["y"])
    for f, g in floors.items():
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch in "@H" and (f, x, y) not in linked:
                    msg = f"{where(f, x, y)} : {'escalier' if ch == '@' else 'échelle'} sans lien"
                    (warn if auto else err)(msg + (" (point de reprise du niveau v1)" if auto else ""))

    # holes: every D cell belongs to a hole with a « lien trou »
    drop = {c: (h["b"]["f"], h["b"]["x"], h["b"]["y"]) for h in lvl.get("trous", []) for c in h["cells"]}
    for f, g in floors.items():
        for y, row in enumerate(g):
            for x, t in enumerate(row):
                if t == "D" and (f, x, y) not in drop:
                    err(f"{where(f, x, y)} : trou sans lien (ligne « lien trou ÉTAGE x,y -> ÉTAGE x,y »)")

    # yellow doors: the room must have at least one enemy (with none, nothing to defeat: taken as open)
    yellows = yellow_doors(lvl)
    for d in yellows:
        x, y = d["doors"][0]
        if not d["enemies"]:
            warn(f"{where(d['f'], x, y)} : porte jaune sans aucun ennemi dans sa salle "
                 f"(ni d'un côté ni de l'autre) : rien à vaincre pour l'ouvrir (supposée ouverte)")
        for i, sd in enumerate(d["sides"], 1):
            probs.append(("info", f"{where(d['f'], x, y)} : porte jaune ({len(d['doors'])} case(s)), côté {i} "
                                  f"({len(sd['room'])} cases) : "
                                  + (f"s'ouvre quand ses {len(sd['enemies'])} ennemi(s) sont vaincus : "
                                     + " ".join(f"{o['k']}@{o['x']},{o['y']}" for o in sd["enemies"])
                                     if sd["enemies"] else "aucun ennemi, ne l'ouvre pas")))

    fin = lvl.get("fin")
    if fin and not any(o["k"] == fin["boss"] for o in lvl["objs"]):
        err(f"objets.txt : fin {fin['boss']} : pas de {fin['boss']} dans les étages")

    if not lvl.get("depart"):
        return probs

    objs = {(o["f"], o["x"], o["y"]): o for o in lvl["objs"]}
    cells_of = {}
    for o in lvl["objs"]:
        cs = [(o["f"], o["x"] + dx, o["y"] + dy) for dx in (0, 1) for dy in (0, 1)] \
            if o["k"] in BIG else [(o["f"], o["x"], o["y"])]
        for c in cs:
            cells_of[c] = o

    def ch(c):
        f, x, y = c
        if f not in floors or not (0 <= x < W and 0 <= y < H):
            return "#"
        return floors[f][y][x]

    def neigh(c):
        if ch(c) == "D":          # falling: the only way out of a hole cell is its landing
            if c in drop:
                yield drop[c]
            return
        f, x, y = c
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yield (f, x + dx, y + dy)
        if c in linked:
            yield linked[c]

    def flood(start, opened):
        seen, touched, q = {start}, set(), deque([start])
        while q:
            c = q.popleft()
            for n in neigh(c):
                if n in seen:
                    continue
                o = cells_of.get(n)
                t = ch(n)
                if ((t in BLOCKING or t == "j") and n not in opened) or (o and o["k"] in SOLID_OBJ):
                    touched.add(n)
                    continue
                seen.add(n)
                q.append(n)
        return seen, touched

    def with_keys(start):
        """Flood from start, picking keys and opening doors until nothing changes."""
        opened, small_used = set(), 0
        while True:
            seen, touched = flood(start, opened)
            got = [o for o in lvl["objs"] if o["c"] in KEY_DOOR and
                   any(c in seen or c in touched for c, oo in cells_of.items() if oo is o)]
            smalls = sum(o["c"] == "petite-cle" for o in got)
            big = any(o["c"] == "grande-cle" for o in got)
            frontier = sorted(c for c in touched if ch(c) in "rn" and c not in opened)
            new = None
            for c in frontier:
                if ch(c) == "n" and big:
                    new = c
                    break
                if ch(c) == "r" and smalls > small_used:
                    new = c
                    small_used += 1
                    break
            if not new:
                # a yellow door opens once every enemy of its room is reachable without it
                for d in yellows:
                    cells = {(d["f"], x, y) for x, y in d["doors"]}
                    if cells <= opened or not (cells & touched):
                        continue
                    if not d["enemies"] or any(
                            sd["enemies"] and all(any(c in seen for c, oo in cells_of.items() if oo is o)
                                                  for o in sd["enemies"]) for sd in d["sides"]):
                        opened |= cells
                        new = True
            if not new:
                return seen, touched, opened
            if new is not True:
                opened.add(new)

    e = lvl["depart"]
    start = (e["f"], e["x"], e["y"])
    seen, touched, opened = with_keys(start)
    reach = seen | touched

    # holes: from each landing (reached), a way back to the start, even with no key in hand
    for h in lvl.get("trous", []):
        land = (h["b"]["f"], h["b"]["x"], h["b"]["y"])
        a = (h["a"]["f"], h["a"]["x"], h["a"]["y"])
        if not any(c in seen for c in h["cells"]):
            warn(f"{where(*a)} : trou jamais atteint depuis le départ")
            continue
        back, _, _ = with_keys(land)
        if start not in back:
            err(f"{where(*land)} : arrivée du trou {where(*a)} : pas de chemin de retour vers le départ "
                f"(le héros resterait bloqué en bas)")

    # locked doors left closed
    for f, g in floors.items():
        for y, row in enumerate(g):
            for x, t in enumerate(row):
                c = (f, x, y)
                if t in "rn" and c not in opened:
                    if c in touched:
                        key = "petite clé" if t == "r" else "grande clé"
                        err(f"{where(*c)} : {DOOR_NAME[t]} sans {key} possible avant elle")
                    else:
                        warn(f"{where(*c)} : {DOOR_NAME[t]} jamais atteinte")

    # yellow doors left closed
    for d in yellows:
        cells = {(d["f"], x, y) for x, y in d["doors"]}
        c0 = (d["f"], *d["doors"][0])
        if cells <= opened:
            continue
        if cells & touched:
            miss = [o for o in d["enemies"] if not any(c in seen for c, oo in cells_of.items() if oo is o)]
            err(f"{where(*c0)} : porte jaune qui ne s'ouvre jamais : aucun de ses côtés n'a tous ses ennemis "
                "atteignables sans passer par elle (inatteignables : "
                + " ".join(f"{o['k']}@{o['x']},{o['y']}" for o in miss) + ")")
        else:
            warn(f"{where(*c0)} : porte jaune jamais atteinte")

    # unreached keys: behind their own door?
    for o in lvl["objs"]:
        c0 = (o["f"], o["x"], o["y"])
        if o["c"] in KEY_DOOR and c0 not in reach:
            door = KEY_DOOR[o["c"]]
            region, q, behind = {c0}, deque([c0]), None
            while q and not behind:
                c = q.popleft()
                for n in neigh(c):
                    if n in region:
                        continue
                    t = ch(n)
                    if t == door and n in touched:
                        behind = n
                        break
                    if t in BLOCKING:
                        continue
                    region.add(n)
                    q.append(n)
            what = o["c"].replace("-", " ")
            if behind:
                err(f"{where(*c0)} : {what} ({o['k']}) derrière sa propre {DOOR_NAME[door]} "
                    f"({where(*behind)})")
            else:
                err(f"{where(*c0)} : {what} ({o['k']}) inatteignable")

    # save points: on reachable floor (walked on, not only touched)
    for sv in lvl.get("saves", []):
        c0 = (sv["f"], sv["x"], sv["y"])
        if c0 not in seen:
            err(f"{where(*c0)} : point de sauvegarde inatteignable depuis le départ")

    for o in lvl["objs"]:
        c0 = (o["f"], o["x"], o["y"])
        if o["k"] in ("roi", "reine", "roi-scorpion", "coffre", "sol") and c0 not in reach \
                and o["c"] not in KEY_DOOR:
            err(f"{where(*c0)} : {o['k']} inatteignable depuis le départ")

    # secret passages: walls broken with a bomb, taken as passable here
    for f, g in floors.items():
        for y, row in enumerate(g):
            for x, t in enumerate(row):
                if t == "s":
                    probs.append(("info", f"{where(f, x, y)} : passage secret (mur à casser à la bombe), "
                                          "supposé franchissable pour l'atteignabilité"))
                elif t == "^":
                    probs.append(("info", f"{where(f, x, y)} : piège à pics, supposé franchissable"))

    # isolated floor: one warning per region
    left = set()
    for f, g in floors.items():
        for y, row in enumerate(g):
            for x, t in enumerate(row):
                # hole cells: falling in any of them is enough (the middle one is never walked on)
                if t not in "# sD" and (f, x, y) not in reach:
                    left.add((f, x, y))
    while left:
        c0 = min(left)
        region, q = {c0}, deque([c0])
        while q:
            c = q.popleft()
            for n in neigh(c):
                if n in left and n not in region:
                    region.add(n)
                    q.append(n)
        left -= region
        warn(f"{where(*c0)} : sol isolé, {len(region)} case(s) jamais atteinte(s) depuis le départ")
    return probs


def report(path, quiet_warnings=False):
    lvl, probs = load(path)
    if lvl:
        probs = check(lvl, probs)
    errs = [m for s, m in probs if s == "erreur"]
    warns = [m for s, m in probs if s == "avertissement"]
    infos = [m for s, m in probs if s == "info"]
    for m in errs:
        print("ERREUR :", m)
    if quiet_warnings and len(warns) > 5:
        for m in warns[:5]:
            print("avertissement :", m)
        print(f"avertissement : … et {len(warns) - 5} autre(s) (python3 tools/check_level.py {path})")
    else:
        for m in warns:
            print("avertissement :", m)
    if not quiet_warnings:
        for m in infos:
            print("info :", m)
    print(f"{path} : {len(errs)} erreur(s), {len(warns)} avertissement(s) "
          "(blocs bleus et verts, portes violettes et jaunes, pièges supposés franchissables : puzzle non vérifié)")
    return lvl, errs


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    _, errs = report(sys.argv[1])
    sys.exit(1 if errs else 0)
