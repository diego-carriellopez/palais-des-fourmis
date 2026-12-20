#!/usr/bin/env python3
"""Assemble dist/index.html en injectant un niveau dans src/game.template.html.

Les sprites (src/sprites.js) sont collés à la place du marqueur /*__SPRITES__*/ :
la sortie reste un seul fichier HTML, sans réseau. Une copie à jour de src/sprites.js
et de la planche art/prototype/style.html va dans dist/aide/.

Usage : python3 tools/build.py [niveau ...]   (ex. data/palais-1/ ou data/level-v1.json)
Sans argument : tous les palais connus (data/palais-*/, clé = le numéro après « palais- ») sont
injectés dans le même HTML à la place de __LEVELS__ : const LEVELS={"1":{…},"2":{…}}, plus la salle de
test data/essai-p2/ sous la clé "essai" (pas un palais jouable : son id commence par « essai »).
Le jeu choisit le palais par l'URL (?palais=2) ; sans paramètre, le palais 1.
Avec des arguments : ces niveaux seulement, numérotés "1", "2"… dans l'ordre donné.
Chaque niveau est injecté au format v2 (un .json v1 est converti en mémoire).
tools/check_level.py est lancé d'abord sur chacun : une erreur bloquante arrête la construction
et dist/index.html n'est pas modifié.

Application installable (PWA, voir docs/ARCHITECTURE.md) : la police pixel (src/fonts/) est embarquée en base64
à la place de /*__FONT__*/ ; dist/ reçoit aussi manifest.webmanifest, icons/ (PNG de src/icons/, produits par
tools/make_icons.py) et sw.js. VERSION = hash du contenu (HTML + manifest + icônes), injecté dans sw.js
(__VERSION__) et dans le jeu (__BUILD__) : chaque build différent est récupéré à la prochaine ouverture en ligne.
"""
import base64
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "tools"))
from check_level import report  # noqa: E402
from level_v2 import to_json  # noqa: E402

# Par défaut : tous les palais de data/palais-*/ (le palais 1 est celui du jeu sans ?palais=).
# Le v1 seul : python3 tools/build.py data/level-v1.json


def resolve(arg):
    p = pathlib.Path(arg)
    if not p.is_absolute():
        p = (pathlib.Path.cwd() / p) if p.exists() else root / arg
    return p


def palais_key(p):
    k = p.name[len("palais-"):]
    return (0, int(k)) if k.isdigit() else (1, k)


if len(sys.argv) > 1:
    paths = {str(i + 1): resolve(a) for i, a in enumerate(sys.argv[1:])}
else:
    found = sorted((d for d in (root / "data").glob("palais-*") if d.is_dir()), key=palais_key)
    paths = {d.name[len("palais-"):]: d for d in found}
    # salle de test (pas un palais jouable) : data/essai-p2/, clé « essai » (?palais=essai), pour tools/test_input.py
    if (root / "data/essai-p2").is_dir():
        paths["essai"] = root / "data/essai-p2"
assert "1" in paths, "le palais 1 (data/palais-1/) est obligatoire : c'est le palais par défaut"

levels = {}
for key, level_path in paths.items():
    print(f"palais {key} : {level_path.name}")
    level, errs = report(level_path, quiet_warnings=True)
    if errs or not level:
        print("construction arrêtée : corrige le niveau (dist/index.html inchangé)")
        sys.exit(1)
    levels[key] = level

template = (root / "src/game.template.html").read_text(encoding="utf-8")
assert "__LEVELS__" in template, "marqueur __LEVELS__ absent du modèle"
sprites = (root / "src/sprites.js").read_text(encoding="utf-8")
assert "/*__SPRITES__*/" in template, "marqueur /*__SPRITES__*/ absent du modèle"
assert "</script" not in sprites.lower(), "src/sprites.js ne doit pas contenir </script"
# Le niveau d'abord (le texte des sprites ne doit pas être touché par ce remplacement).
levels_js = "{" + ",".join(json.dumps(k) + ":" + to_json(lv) for k, lv in levels.items()) + "}"
html = template.replace("__LEVELS__", levels_js, 1).replace("/*__SPRITES__*/", sprites, 1)
# Police pixel embarquée : aucune requête réseau au lancement, le jeu marche hors ligne.
assert "/*__FONT__*/" in html, "marqueur /*__FONT__*/ absent du modèle"
font = base64.b64encode((root / "src/fonts/PressStart2P-latin.woff2").read_bytes()).decode()
html = html.replace("/*__FONT__*/", "@font-face{font-family:'Press Start 2P';font-style:normal;font-weight:400;"
                    "font-display:swap;src:url(data:font/woff2;base64," + font + ") format('woff2');}", 1)
# Version = hash de tout ce que le service worker met en cache.
icons = sorted((root / "src/icons").glob("*.png"))
if len(icons) < 3:
    print("icônes manquantes dans src/icons/ : lance .venv/bin/python tools/make_icons.py")
    sys.exit(1)
manifest = (root / "src/manifest.webmanifest").read_bytes()
h = hashlib.sha256(html.encode("utf-8") + manifest + (root / "src/sw.js").read_bytes())
for ic in icons:
    h.update(ic.read_bytes())
version = h.hexdigest()[:10]
assert "__BUILD__" in html, "marqueur __BUILD__ absent du modèle"
html = html.replace("'__BUILD__'", "'" + version + "'", 1)

# Vérification de syntaxe du JavaScript si node est installé (avant d'écrire dist/).
if shutil.which("node"):
    start = html.index("<script>") + len("<script>")
    end = html.rindex("</script>")
    tmp = root / "dist/_check.js"
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text(html[start:end], encoding="utf-8")
    r = subprocess.run(["node", "--check", str(tmp)], capture_output=True, text=True)
    tmp.unlink()
    if r.returncode:
        print("ERREUR de syntaxe JavaScript (dist/index.html inchangé) :\n" + r.stderr)
        sys.exit(1)
    print("syntaxe JavaScript OK")
else:
    print("node absent : vérification de syntaxe ignorée")

out = root / "dist/index.html"
out.write_text(html, encoding="utf-8")
# PWA : manifest, icônes et service worker (sw.js à la racine de dist/ pour couvrir tout le site).
(root / "dist/manifest.webmanifest").write_bytes(manifest)
(root / "dist/icons").mkdir(exist_ok=True)
for ic in icons:
    shutil.copyfile(ic, root / "dist/icons" / ic.name)
sw = (root / "src/sw.js").read_text(encoding="utf-8")
assert "__VERSION__" in sw, "marqueur __VERSION__ absent de src/sw.js"
(root / "dist/sw.js").write_text(sw.replace("__VERSION__", version, 1), encoding="utf-8")
print(f"PWA : version {version} (manifest.webmanifest, sw.js, icons/)")
print(f"écrit {out} ({len(html)//1024} Ko) avec "
      + " ; ".join(f"palais {k} = {paths[k].name} (étages : {' '.join(lv['floors'])})" for k, lv in levels.items()))
shutil.copyfile(root / "src/manette.html", root / "dist/manette.html")  # page de test de manette
# Planche des sprites pour la tablette : dist/aide/style.html charge la copie voisine de sprites.js.
aide = root / "dist/aide"
aide.mkdir(exist_ok=True)
shutil.copyfile(root / "src/sprites.js", aide / "sprites.js")
planche = (root / "art/prototype/style.html").read_text(encoding="utf-8")
(aide / "style.html").write_text(planche.replace("../../src/sprites.js", "sprites.js"), encoding="utf-8")
