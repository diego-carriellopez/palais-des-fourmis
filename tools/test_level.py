#!/usr/bin/env python3
"""Prove that check_level catches broken levels.

Usage : python3 tools/test_level.py [data/palais-1/ ...]
Starts from data/essai-v2/ (must pass), then builds deliberately wrong copies in a
temporary folder and checks that each one gives the expected error.
"""
import pathlib
import shutil
import sys
import tempfile

root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "tools"))
from check_level import check  # noqa: E402
from level_v2 import load  # noqa: E402

ESSAI = root / "data/essai-v2"

# Palais 2 trial level (new elements): written to the temporary folder, not to data/.
# Floor 1: start room (green scorpion, small key on the floor, entrance) | yellow door 5,2 |
# room with a pink scorpion, a trap and the hole D (9-10,2-3) ; ladder 12,6 back from -1.
# Floor -1: landing 2,2 next to the scorpion king (2x2) and the ladder 4,6 ; red door 5,2 ;
# heart piece on the floor 8,2.
ESSAI_P2 = {
    "etage-1.txt": """\
   01234567890123
00|##############
01|#....#.......#
02|#.V..j...DD..#
03|#....#...DD..#
04|#..*.#.^.....#
05|#.E..#.......#
06|#....#..S...H#
07|##############
""",
    "etage-m1.txt": """\
   01234567890123
00|##############
01|#....#.......#
02|#....r..*....#
03|#....#.......#
04|#.ZZ.#.......#
05|#.ZZ.#.......#
06|#...H#.......#
07|##############
""",
    "objets.txt": """\
depart 1 1,4
fin roi-scorpion bijou -> entree
lien trou 1 9,2 -> -1 2,2
lien echelle -1 4,6 <-> 1 12,6
1 2,2 scorpion-vert
1 8,6 scorpion-rose coeur
1 3,4 sol petite-cle
-1 8,2 sol morceau-coeur
-1 2,4 roi-scorpion coeur-entier
""",
}


def errors(folder):
    lvl, probs = load(folder)
    if lvl:
        probs = check(lvl, probs)
    return [m for s, m in probs if s == "erreur"]


def problems(folder, sev):
    lvl, probs = load(folder)
    if lvl:
        probs = check(lvl, probs)
    return [m for s, m in probs if s == sev]


def variant(tmp, name, edits, base=None):
    """Copy the trial level (data/essai-v2, or the palais 2 one if base is a dict) and apply
    edits {file: [(old, new), ...]}."""
    d = pathlib.Path(tmp) / name
    if base is None:
        shutil.copytree(ESSAI, d)
    else:
        d.mkdir()
        for fname, text in base.items():
            (d / fname).write_text(text, encoding="utf-8")
    for fname, subs in edits.items():
        p = d / fname
        text = p.read_text(encoding="utf-8")
        for old, new in subs:
            assert old in text, f"{name}: {old!r} absent de {fname}"
            text = text.replace(old, new, 1)
        p.write_text(text, encoding="utf-8")
    return d


CASES = [
    # (name, edits, text expected in one of the errors)
    ("porte-sans-cle",
     {"objets.txt": [("RC 2,2 coffre petite-cle", "RC 2,2 coffre bombe")]},
     "porte rouge sans petite clé possible"),
    ("cle-derriere-sa-porte",
     # the chest with the small key moves into the room behind the red door
     {"etage-rc.txt": [("02|#.C..r", "02|#....r"), ("01|#....#.....#", "01|#....#C....#")],
      "objets.txt": [("RC 2,2 coffre", "RC 6,1 coffre")]},
     "derrière sa propre porte rouge"),
    ("caractere-faux",
     # objets.txt says "coffre" on the cell of the green ant
     {"objets.txt": [("RC 8,2 fourmi2 fleche:10", "RC 8,2 coffre fleche:10")]},
     "coffre attendu ('C'), trouvé fourmi2"),
    ("grande-cle-derriere-porte-noire",
     {"etage-1.txt": [("02|#..3...n...#", "02|#..3...nP..#")],
      "objets.txt": [("1 2,5 pot grande-cle", "1 2,5 pot rien\n1 8,2 pot grande-cle")]},
     "derrière sa propre porte noire"),
    ("sans-depart",
     {"objets.txt": [("depart RC 2,6", "")]},
     "pas de ligne « depart"),
    ("depart-dans-un-mur",
     {"objets.txt": [("depart RC 2,6", "depart RC 0,6")]},
     "le départ tombe sur une case non marchable"),
    ("caractere-inconnu",
     {"etage-1.txt": [("06|#..t.......#", "06|#..t...Q...#")]},
     "caractère inconnu 'Q'"),
    ("sauvegarde-dans-un-mur",
     {"objets.txt": [("depart RC 2,6", "depart RC 2,6\nsauvegarde 1 0,3")]},
     "le point de sauvegarde doit être sur du sol libre"),
    ("sauvegarde-sur-un-objet",
     {"objets.txt": [("depart RC 2,6", "depart RC 2,6\nsauvegarde RC 8,6")]},
     "le point de sauvegarde doit être sur du sol libre ('.', 't' ou 'E'), trouvé '.', pot"),
    ("sauvegarde-inatteignable",
     # a floor cell walled in on every side (row 0 of RC)
     {"etage-rc.txt": [("00|############", "00|#####.######")],
      "objets.txt": [("depart RC 2,6", "depart RC 2,6\nsauvegarde RC 5,0")]},
     "point de sauvegarde inatteignable"),
]


# palais 2: (name, edits on ESSAI_P2, severity, expected text)
CASES_P2 = [
    ("p2-porte-jaune-sans-ennemi",
     {"etage-1.txt": [("02|#.V..j", "02|#....j"), ("06|#....#..S...H#", "06|#....#......H#")],
      "objets.txt": [("1 2,2 scorpion-vert\n", ""), ("1 8,6 scorpion-rose coeur\n", "")]},
     "avertissement", "porte jaune sans aucun ennemi dans sa salle"),
    ("p2-porte-jaune-bloquee",
     # the only enemy of the near side is gone and the far side's one sits behind the door
     {"etage-1.txt": [("02|#.V..j", "02|#....j")], "objets.txt": [("1 2,2 scorpion-vert\n", "")]},
     "erreur", "porte jaune qui ne s'ouvre jamais"),
    ("p2-trou-sans-retour",
     # no ladder: once fallen, the hero stays down
     {"etage-1.txt": [("#..S...H#", "#..S....#")], "etage-m1.txt": [("#...H#", "#....#")],
      "objets.txt": [("lien echelle -1 4,6 <-> 1 12,6\n", "")]},
     "erreur", "pas de chemin de retour vers le départ"),
    ("p2-trou-sans-lien",
     {"objets.txt": [("lien trou 1 9,2 -> -1 2,2\n", "")]},
     "erreur", "trou sans lien"),
    ("p2-trou-dans-un-mur",
     {"objets.txt": [("lien trou 1 9,2 -> -1 2,2", "lien trou 1 9,2 -> -1 0,2")]},
     "erreur", "l'arrivée du trou doit être du sol libre"),
    ("p2-trou-a-double-sens",
     {"objets.txt": [("lien trou 1 9,2 -> -1 2,2", "lien trou 1 9,2 <-> -1 2,2")]},
     "erreur", "sens unique"),
    ("p2-roi-scorpion-pas-2x2",
     {"etage-m1.txt": [("05|#.ZZ.#", "05|#.Z..#")]},
     "erreur", "roi-scorpion doit être un bloc 2x2 complet de 'Z'"),
    ("p2-roi-scorpion-inatteignable",
     # the hole drops into the right room, the red door is a wall, no ladder
     {"etage-1.txt": [("#..S...H#", "#..S....#")], "etage-m1.txt": [("#...H#", "#....#"), ("02|#....r", "02|#....#")],
      "objets.txt": [("lien echelle -1 4,6 <-> 1 12,6\n", ""), ("-> -1 2,2", "-> -1 10,4")]},
     "erreur", "roi-scorpion inatteignable depuis le départ"),
    ("p2-grande-cle-au-sol-derriere-porte-noire",
     {"etage-m1.txt": [("02|#....r", "02|#....n")],
      "objets.txt": [("-1 8,2 sol morceau-coeur", "-1 8,2 sol grande-cle")]},
     "erreur", "grande cle (sol) derrière sa propre porte noire"),
    ("p2-fin-sans-son-boss",
     {"objets.txt": [("fin roi-scorpion", "fin reine")]},
     "erreur", "fin reine : pas de reine dans les étages"),
    ("p2-sol-sans-contenu",
     {"objets.txt": [("-1 8,2 sol morceau-coeur", "-1 8,2 sol")]},
     "erreur", "objet posé au sol ('*') sans contenu"),
    ("p2-scorpion-au-mauvais-endroit",
     {"objets.txt": [("1 2,2 scorpion-vert", "1 2,2 scorpion-rose")]},
     "erreur", "scorpion-rose attendu ('S'), trouvé scorpion-vert"),
]


def check_p2_ok(tmp):
    """The palais 2 trial level passes (0 error, 0 warning) and its JSON holds the new elements."""
    import json
    from level_v2 import to_json
    d = variant(tmp, "essai-p2", {}, ESSAI_P2)
    lvl, probs = load(d)
    probs = check(lvl, probs)
    bad = [f"{s} : {m}" for s, m in probs if s != "info"]
    js = json.loads(to_json(lvl))
    kinds = sorted(o["k"] for o in js["objs"])
    expect = {
        "objets": kinds == ["roi-scorpion", "scorpion-rose", "scorpion-vert", "sol", "sol"],
        "sol": {"f": "1", "x": 3, "y": 4, "k": "sol", "c": "petite-cle"} in js["objs"],
        "roi": {"f": "-1", "x": 2, "y": 4, "k": "roi-scorpion", "c": "coeur-entier"} in js["objs"],
        "trous": sorted((t["x"], t["y"]) for t in js["trous"]) == [(9, 2), (9, 3), (10, 2), (10, 3)]
                 and all(t["f"] == "1" and t["vers"] == {"f": "-1", "x": 2, "y": 2} for t in js["trous"]),
        "liens sans trou": [l["t"] for l in js["links"]] == ["echelle"],
        "jaunes": js["jaunes"] == [{"f": "1", "x": 5, "y": 2, "salles": [[{"x": 8, "y": 6}], [{"x": 2, "y": 2}]]}],
        "pieges": js["pieges"] == [{"f": "1", "x": 7, "y": 4}],
        "grilles": js["floors"]["1"][2] == "#....j...DD..#" and js["floors"]["-1"][4] == "#....#.......#",
        "fin": js["fin"] == {"boss": "roi-scorpion", "objet": "bijou", "vers": "entree"},
    }
    hit = not bad and all(expect.values())
    print(("OK  " if hit else "RATÉ") + " essai palais 2 (scorpions, roi scorpion, sol, piège, porte jaune, trou) "
          "sans erreur ni avertissement, JSON complet")
    for m in bad:
        print("       ", m)
    for k, v in expect.items():
        if not v:
            print("        JSON faux :", k)
    return hit


def main():
    ok = True
    base = errors(ESSAI)
    print(("OK  " if not base else "RATÉ") + f" data/essai-v2 sans erreur {base or ''}")
    ok &= not base
    # an optional folder given on the command line (ex. data/palais-1/) must pass too
    for extra in sys.argv[1:]:
        errs = errors(pathlib.Path(extra))
        print(("OK  " if not errs else "RATÉ") + f" {extra} sans erreur {errs or ''}")
        ok &= not errs
    with tempfile.TemporaryDirectory() as tmp:
        ok &= check_save_ok(tmp)
    with tempfile.TemporaryDirectory() as tmp:
        ok &= check_p2_ok(tmp)
        for name, edits, sev, expect in CASES_P2:
            got = problems(variant(tmp, name, edits, ESSAI_P2), sev)
            hit = any(expect in e for e in got)
            ok &= hit
            print(("OK  " if hit else "RATÉ") + f" {name} : {sev} attendu « {expect} »")
            if not hit:
                for e in got:
                    print("       ", e)
    with tempfile.TemporaryDirectory() as tmp:
        for name, edits, expect in CASES:
            errs = errors(variant(tmp, name, edits))
            hit = any(expect in e for e in errs)
            ok &= hit
            print(("OK  " if hit else "RATÉ") + f" {name} : attendu « {expect} »")
            for e in errs:
                print("       ", e)
    sys.exit(0 if ok else 1)


def check_save_ok(tmp):
    """A valid save point is accepted and exported in the JSON (saves, id)."""
    import json
    from level_v2 import to_json
    d = variant(tmp, "sauvegarde-ok", {"objets.txt": [("depart RC 2,6", "depart RC 2,6\nsauvegarde 1 5,4")]})
    lvl, probs = load(d)
    errs = [m for s, m in check(lvl, probs) if s == "erreur"]
    js = json.loads(to_json(lvl))
    hit = not errs and js["saves"] == [{"f": "1", "x": 5, "y": 4}] and js["id"] == "sauvegarde-ok"
    print(("OK  " if hit else "RATÉ") + " sauvegarde 1 5,4 acceptée, exportée dans saves (et id = nom du dossier)")
    for e in errs:
        print("       ", e)
    return hit


if __name__ == "__main__":
    main()
