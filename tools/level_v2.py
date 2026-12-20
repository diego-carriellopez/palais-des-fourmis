#!/usr/bin/env python3
"""Level format v2: parse a level folder (one text file per floor + objets.txt)
into the dict injected into the game, or convert a v1 .json into the same dict.

No dependency. See docs/ARCHITECTURE.md, "Format de niveau v2".

    from level_v2 import load
    level, problems = load("data/palais-1")      # or "data/level-v1.json"

`problems` is a list of (severity, message), severity in {"erreur", "avertissement"}.
Coordinates are x,y = column,row, as on the paper sheet.
"""
import json
import pathlib
import re

FLOORS = ["-1", "RC", "1", "2"]
FLOOR_FILES = {"-1": "etage-m1.txt", "RC": "etage-rc.txt", "1": "etage-1.txt", "2": "etage-2.txt"}

TERRAIN = set("#. tbvrn@HEs^jD")  # E = case "entrée du palais" (sol marchable, plusieurs possibles)
                                  # s = passage secret : mur qui se casse à la bombe (solide)
                                  # palais 2 : ^ piège à pics (marchable), j porte jaune (s'ouvre quand
                                  # sa salle est vidée de ses ennemis), D trou (lien « trou » à sens unique)
# object character -> object type (name used in objets.txt and in the JSON)
OBJ_CHARS = {
    "P": "pot", "C": "coffre", "T": "tourelle", "G": "bloc",
    "O": "orbe", "M": "potion", "2": "fourmi2", "3": "fourmi3", "5": "fourmi5",
    "R": "reine", "K": "roi",
    # palais 2
    "V": "scorpion-vert", "S": "scorpion-rose", "Z": "roi-scorpion", "*": "sol",
}
BIG = {"reine", "roi", "roi-scorpion"}   # bosses drawn as a full 2x2 block of their character
BOSSES = BIG                              # allowed in « fin BOSS objet -> entree »
ENEMIES = {"fourmi2", "fourmi3", "fourmi5", "scorpion-vert", "scorpion-rose", "reine", "roi", "roi-scorpion"}
ROOM = set(".tbE^")   # cells of a room (yellow doors): floor, carpet, blue block, entrance, trap
TYPE_CHAR = {v: k for k, v in OBJ_CHARS.items()}
WALKABLE = set(".tbv@HE")   # where the hero may start ("r"/"n" doors and walls excluded)
TYPE_ALIASES = {"bloc-vert": "bloc", "magie": "potion", "orb": "orbe", "turret": "tourelle"}
CONTENTS = {"rien", "piece", "coeur", "coeur-entier", "morceau-coeur", "bombe", "magie",
            "bijou", "petite-cle", "grande-cle", "bottes", "arc", "hasard",
            "capsule-docteur-l"}  # capsule du Docteur L : boule composée de L-1 (palais 2, P2.3)
LINK_CHAR = {"escalier": "@", "echelle": "H"}   # two-way links (<->) ; « trou » (D) is one-way (->)
SAVE_OK = set(".tE")        # a save point lies on plain floor, carpet or entrance (no door, stairs, ladder, blue block)

ROW_RE = re.compile(r"^\s*(\d+)\|(.*)$")


def where(f, x, y):
    return f"étage {f}, case {x},{y}"


def valid_content(c):
    if c in CONTENTS:
        return True
    m = re.fullmatch(r"fleche:(\d+)", c)
    return bool(m) and int(m.group(1)) > 0


def read_floor(text):
    """Return (rows, ruler_width). Ruler and row numbers are ignored."""
    lines = text.splitlines()
    numbered = any(ROW_RE.match(l) for l in lines)
    rows, ruler = [], 0
    for l in lines:
        if numbered:
            m = ROW_RE.match(l)
            if m:
                rows.append(m.group(2).rstrip("\r\n"))
            elif l.strip() and l.strip()[0].isdigit():
                ruler = max(ruler, len(l.strip()))  # "   0123456789012..." column ruler
        else:
            rows.append(l)
    if not numbered:   # numbered rows are kept even when empty (a floor may be empty at the bottom)
        while rows and not rows[-1].strip():
            rows.pop()
    return rows, ruler


def parse_dir(folder):
    folder = pathlib.Path(folder)
    probs = []
    err = lambda m: probs.append(("erreur", m))
    warn = lambda m: probs.append(("avertissement", m))

    raw = {}
    for f in FLOORS:
        p = folder / FLOOR_FILES[f]
        if p.exists():
            raw[f] = read_floor(p.read_text(encoding="utf-8"))
    if not raw:
        err(f"aucun fichier d'étage dans {folder} (attendu : {', '.join(FLOOR_FILES.values())})")
        return None, probs

    heights = {f: len(r[0]) for f, r in raw.items()}
    if len(set(heights.values())) > 1:
        err("les étages n'ont pas le même nombre de lignes : "
            + ", ".join(f"{f}={h}" for f, h in heights.items()))
    H = max(heights.values())
    W = max(max([len(l) for l in r[0]] + [r[1]]) for r in raw.values())

    floors, objs, entrees = {}, [], 0
    for f, (rows, _) in raw.items():
        rows = [r.ljust(W) for r in rows] + [" " * W] * (H - len(rows))
        grid = [list(r) for r in rows]
        claimed = set()
        for y in range(H):
            for x in range(W):
                ch = grid[y][x]
                if ch in TERRAIN:
                    entrees += ch == "E"
                    continue
                if ch not in OBJ_CHARS:
                    err(f"{where(f, x, y)} : caractère inconnu {ch!r}")
                    grid[y][x] = "."
                    continue
                k = OBJ_CHARS[ch]
                if k in BIG:
                    if (x, y) in claimed:
                        grid[y][x] = "."
                        continue
                    block = [(x + 1, y), (x, y + 1), (x + 1, y + 1)]
                    if all(0 <= bx < W and 0 <= by < H and grid[by][bx] == ch and (bx, by) not in claimed
                           for bx, by in block):
                        claimed.update(block)
                    else:
                        err(f"{where(f, x, y)} : {k} doit être un bloc 2x2 complet de '{ch}'")
                grid[y][x] = "."
                objs.append({"f": f, "x": x, "y": y, "k": k, "c": None})
        floors[f] = ["".join(r) for r in grid]
    if not entrees:
        warn("aucune case d'entrée 'E' dans les étages")

    lvl = {"version": 2, "id": folder.name, "w": W, "h": H, "floors": floors, "objs": objs, "links": [],
           "trous": [], "depart": None, "fin": None, "saves": [], "auto": False}
    p = folder / "objets.txt"
    if p.exists():
        parse_objets(p.read_text(encoding="utf-8"), lvl, probs)
    else:
        warn("pas de fichier objets.txt : aucun contenu, aucun lien")
    d = lvl["depart"]
    if not d:
        err("objets.txt : pas de ligne « depart ÉTAGE x,y » (point de départ du héros)")
    else:
        t, o = tile(lvl, d["f"], d["x"], d["y"]), obj_at(lvl, d["f"], d["x"], d["y"])
        if t not in WALKABLE or o:
            err(f"{where(d['f'], d['x'], d['y'])} : le départ tombe sur une case non marchable "
                f"({t!r}{', ' + o['k'] if o else ''})")
            lvl["depart"] = None
    for s in list(lvl["saves"]):
        t, o = tile(lvl, s["f"], s["x"], s["y"]), obj_at(lvl, s["f"], s["x"], s["y"])
        if t not in SAVE_OK or o:
            err(f"objets.txt ligne {s['n']} : {where(s['f'], s['x'], s['y'])} : le point de sauvegarde doit être "
                f"sur du sol libre ('.', 't' ou 'E'), trouvé {t!r}{', ' + o['k'] if o else ''}")
            lvl["saves"].remove(s)
        elif d and (s["f"], s["x"], s["y"]) == (d["f"], d["x"], d["y"]):
            warn(f"objets.txt ligne {s['n']} : le départ est déjà un point de sauvegarde")
    return lvl, probs


def parse_pos(fl, xy):
    f = fl.upper() if fl.upper() == "RC" else fl
    if f not in FLOORS:
        raise ValueError(f"étage inconnu {fl!r} (attendu : -1 RC 1 2)")
    m = re.fullmatch(r"(\d+),(\d+)", xy)
    if not m:
        raise ValueError(f"case {xy!r} illisible (attendu x,y)")
    return f, int(m.group(1)), int(m.group(2))


def obj_at(lvl, f, x, y):
    for o in lvl["objs"]:
        if o["f"] != f:
            continue
        if o["k"] in BIG:
            if o["x"] <= x <= o["x"] + 1 and o["y"] <= y <= o["y"] + 1:
                return o
        elif o["x"] == x and o["y"] == y:
            return o
    return None


def tile(lvl, f, x, y):
    g = lvl["floors"].get(f)
    if g is None or not (0 <= x < lvl["w"] and 0 <= y < lvl["h"]):
        return None
    return g[y][x]


def parse_objets(text, lvl, probs):
    err = lambda n, m: probs.append(("erreur", f"objets.txt ligne {n} : {m}"))
    warn = lambda n, m: probs.append(("avertissement", f"objets.txt ligne {n} : {m}"))
    seen = {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        t = line.split()
        try:
            if t[0] == "lien" and len(t) > 1 and t[1] == "trou":
                # lien trou ÉTAGE x,y -> ÉTAGE x,y   (one-way ; every D cell of the hole leads there)
                if len(t) != 7 or t[4] != "->":
                    err(n, "attendu « lien trou ÉTAGE x,y -> ÉTAGE x,y » (sens unique : ->)")
                    continue
                a, b = parse_pos(t[2], t[3]), parse_pos(t[5], t[6])
                bad = False
                for f, *_ in (a, b):
                    if f not in lvl["floors"]:
                        err(n, f"l'étage {f} n'a pas de fichier")
                        bad = True
                if bad:
                    continue
                if tile(lvl, *a) != "D":
                    err(n, f"{where(*a)} : trou attendu ('D'), trouvé {tile(lvl, *a)!r}")
                    continue
                tb, ob = tile(lvl, *b), obj_at(lvl, *b)
                if tb not in WALKABLE or ob:
                    err(n, f"{where(*b)} : l'arrivée du trou doit être du sol libre, trouvé {tb!r}"
                           f"{', ' + ob['k'] if ob else ''}")
                    continue
                cells = hole_cells(lvl, *a)
                other = next((h for h in lvl["trous"] if (a[0], a[1], a[2]) in h["cells"]), None)
                if other:
                    err(n, f"{where(*a)} : ce trou a déjà un lien (ligne {other['n']})")
                    continue
                lvl["trous"].append({"a": dict(zip("fxy", a)), "b": dict(zip("fxy", b)), "cells": cells, "n": n})
            elif t[0] == "lien":
                # lien escalier ÉTAGE x,y <-> ÉTAGE x,y
                if len(t) != 7 or t[4] != "<->" or t[1] not in LINK_CHAR:
                    err(n, "attendu « lien escalier|echelle ÉTAGE x,y <-> ÉTAGE x,y »")
                    continue
                a, b = parse_pos(t[2], t[3]), parse_pos(t[5], t[6])
                ch = LINK_CHAR[t[1]]
                bad = False
                for f, x, y in (a, b):
                    if f not in lvl["floors"]:
                        err(n, f"l'étage {f} n'a pas de fichier")
                        bad = True
                    elif tile(lvl, f, x, y) != ch:
                        err(n, f"{where(f, x, y)} : {t[1]} attendu ('{ch}'), trouvé {tile(lvl, f, x, y)!r}")
                        bad = True
                if a[0] == b[0] and not bad:
                    warn(n, f"le lien relie deux cases du même étage {a[0]}")
                if not bad:
                    lvl["links"].append({"t": t[1], "a": dict(zip("fxy", a)), "b": dict(zip("fxy", b)), "n": n})
            elif t[0] == "depart":
                # depart ÉTAGE x,y
                if len(t) != 3:
                    err(n, "attendu « depart ÉTAGE x,y »")
                    continue
                if lvl["depart"]:
                    err(n, "deuxième ligne depart")
                    continue
                f, x, y = parse_pos(t[1], t[2])
                lvl["depart"] = {"f": f, "x": x, "y": y}
            elif t[0] == "sauvegarde":
                # sauvegarde ÉTAGE x,y   (point de sauvegarde en plus du départ, qui en est toujours un)
                if len(t) != 3:
                    err(n, "attendu « sauvegarde ÉTAGE x,y »")
                    continue
                f, x, y = parse_pos(t[1], t[2])
                if f not in lvl["floors"]:
                    err(n, f"l'étage {f} n'a pas de fichier")
                    continue
                if any((s["f"], s["x"], s["y"]) == (f, x, y) for s in lvl["saves"]):
                    err(n, f"{where(f, x, y)} : point de sauvegarde en double")
                    continue
                lvl["saves"].append({"f": f, "x": x, "y": y, "n": n})
            elif t[0] == "fin":
                # fin roi bijou -> entree
                if len(t) != 5 or t[3] != "->":
                    err(n, "attendu « fin roi bijou -> entree »")
                    continue
                if t[1] not in BOSSES:
                    err(n, f"boss de fin inconnu {t[1]!r} (attendu : {' '.join(sorted(BOSSES))})")
                    continue
                lvl["fin"] = {"boss": t[1], "objet": t[2], "vers": t[4]}
            else:
                if len(t) not in (3, 4):
                    err(n, "attendu « ÉTAGE x,y type contenu »")
                    continue
                f, x, y = parse_pos(t[0], t[1])
                k = TYPE_ALIASES.get(t[2], t[2])
                c = t[3] if len(t) == 4 else None
                if k not in TYPE_CHAR:
                    err(n, f"type inconnu {t[2]!r}")
                    continue
                o = obj_at(lvl, f, x, y)
                if not o or o["k"] != k:
                    found = o["k"] if o else repr(tile(lvl, f, x, y))
                    err(n, f"{where(f, x, y)} : {k} attendu ('{TYPE_CHAR[k]}'), trouvé {found}")
                    continue
                key = (o["f"], o["x"], o["y"])
                if key in seen:
                    err(n, f"{where(f, x, y)} : déjà décrit ligne {seen[key]}")
                    continue
                seen[key] = n
                if c is not None and not valid_content(c):
                    err(n, f"{where(f, x, y)} : contenu inconnu {c!r}")
                    continue
                o["c"] = c
        except ValueError as e:
            err(n, str(e))
    for o in lvl["objs"]:
        if o["k"] == "coffre" and not o["c"]:
            probs.append(("erreur", f"{where(o['f'], o['x'], o['y'])} : coffre sans contenu dans objets.txt"))
        elif o["k"] == "sol" and not o["c"]:
            probs.append(("erreur", f"{where(o['f'], o['x'], o['y'])} : objet posé au sol ('*') sans contenu "
                                    "dans objets.txt"))
        elif o["k"] == "pot" and not o["c"]:
            probs.append(("avertissement", f"{where(o['f'], o['x'], o['y'])} : pot sans contenu dans objets.txt"))


def hole_cells(lvl, f, x, y):
    """All D cells 4-connected to (f, x, y): one hole = one block of D."""
    cells, todo = {(f, x, y)}, [(f, x, y)]
    while todo:
        _, cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if tile(lvl, f, nx, ny) == "D" and (f, nx, ny) not in cells:
                cells.add((f, nx, ny))
                todo.append((f, nx, ny))
    return sorted(cells)


def yellow_doors(lvl):
    """Yellow doors grouped by block of 'j' (a door drawn on 3 cells is one door).

    Each side of the door is a room: the cells of ROOM 4-connected to the door on that side, without
    crossing a wall, another door (r n v j), a secret passage, stairs, ladder or hole. Its enemies =
    the ENEMIES objects standing in that room (start cells). The door opens as soon as every enemy
    of ONE side is dead (the side the hero has cleared) ; a side without enemy never opens it.
    Returns [{"f", "doors": [(x, y)], "sides": [{"room": set((x, y)), "enemies": [obj]}],
    "enemies": [obj of all sides]}] ; sides without enemy are kept (empty list)."""
    out, done = [], set()
    for f, g in lvl["floors"].items():
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch != "j" or (f, x, y) in done:
                    continue
                doors, todo = {(x, y)}, [(x, y)]
                while todo:
                    cx, cy = todo.pop()
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if tile(lvl, f, nx, ny) == "j" and (nx, ny) not in doors:
                            doors.add((nx, ny))
                            todo.append((nx, ny))
                done.update((f, dx, dy) for dx, dy in doors)
                sides, inroom = [], set()
                for dx0, dy0 in sorted(doors):
                    for sx, sy in ((dx0 + 1, dy0), (dx0 - 1, dy0), (dx0, dy0 + 1), (dx0, dy0 - 1)):
                        if (sx, sy) in inroom or tile(lvl, f, sx, sy) not in ROOM:
                            continue
                        room, todo = {(sx, sy)}, [(sx, sy)]
                        while todo:
                            cx, cy = todo.pop()
                            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                                if (nx, ny) not in room and tile(lvl, f, nx, ny) in ROOM:
                                    room.add((nx, ny))
                                    todo.append((nx, ny))
                        inroom |= room
                        big = lambda o: 1 if o["k"] in BIG else 0
                        enemies = [o for o in lvl["objs"] if o["f"] == f and o["k"] in ENEMIES and
                                   any((o["x"] + dx, o["y"] + dy) in room
                                       for dx in range(big(o) + 1) for dy in range(big(o) + 1))]
                        sides.append({"room": room, "enemies": enemies})
                out.append({"f": f, "doors": sorted(doors), "sides": sides,
                            "enemies": [o for sd in sides for o in sd["enemies"]]})
    return out


V1_TILES = {"o": ".", "y": ".", "d": ".", "r": ".", "X": "v", "S": "@", "B": "b", "#": "#", " ": " "}
V1_ENTS = {"ant": "fourmi5", "gant": "fourmi2", "turret": "tourelle", "ball": "orbe",
           "pot": "pot", "queen": "reine", "king": "roi"}


def convert_v1(v1):
    """v1 dict -> v2 dict on a single floor RC (auto: random ants and chests kept)."""
    probs = []
    rows = ["".join(V1_TILES.get(ch, ".") for ch in r.ljust(v1["w"])) for r in v1["tiles"]]
    objs = []
    for k, x, y in v1["ents"]:
        if k in V1_ENTS:
            objs.append({"f": "RC", "x": x, "y": y, "k": V1_ENTS[k], "c": None})
        else:
            probs.append(("avertissement", f"niveau v1 : entité inconnue {k!r} en {x},{y} ignorée"))
    sx, sy = v1["start"]
    return {"version": 2, "id": "level-v1", "w": v1["w"], "h": v1["h"], "floors": {"RC": rows}, "objs": objs,
            "links": [], "trous": [], "depart": {"f": "RC", "x": sx, "y": sy}, "fin": None, "saves": [], "auto": True}, \
        probs + [("avertissement", "niveau v1 : aucune case d'entrée 'E' (départ = start du v1)")]


def load(path):
    path = pathlib.Path(path)
    if path.is_dir():
        return parse_dir(path)
    return convert_v1(json.loads(path.read_text(encoding="utf-8")))


def to_json(lvl):
    """Compact JSON injected into __LEVELS__ (one per palace; internal fields dropped).

    Secret passages stay 's' in the grids (solid in the game, see wallTileAt)
    and are also listed in `secrets` [{f,x,y}] for the bomb logic to come."""
    out = dict(lvl)
    out["secrets"] = [{"f": f, "x": x, "y": y} for f, g in lvl["floors"].items()
                      for y, row in enumerate(g) for x, ch in enumerate(row) if ch == "s"]
    out["links"] = [{k: v for k, v in l.items() if k != "n"} for l in lvl["links"]]
    # points de sauvegarde (en plus du départ) ; id = nom du dossier, clé de la sauvegarde du navigateur
    out["saves"] = [{k: v for k, v in s.items() if k != "n"} for s in lvl.get("saves", [])]
    # palais 2 (only when present, so the palais 1 JSON does not change).
    # Holes are NOT in `links`: the game reads links both ways (LINKS), a hole is one-way.
    trous = [{"f": f, "x": x, "y": y, "vers": dict(h["b"])} for h in lvl.get("trous", []) for f, x, y in h["cells"]]
    out.pop("trous", None)
    if trous:
        out["trous"] = trous
    jaunes = [{"f": d["f"], "x": x, "y": y,
               "salles": [[{"x": o["x"], "y": o["y"]} for o in sd["enemies"]] for sd in d["sides"] if sd["enemies"]]}
              for d in yellow_doors(lvl) for x, y in d["doors"]]
    if jaunes:
        out["jaunes"] = jaunes
    pieges = [{"f": f, "x": x, "y": y} for f, g in lvl["floors"].items()
              for y, row in enumerate(g) for x, ch in enumerate(row) if ch == "^"]
    if pieges:
        out["pieges"] = pieges
    return json.dumps(out, ensure_ascii=False, separators=(",", ":"))
