#!/usr/bin/env python3
"""Render offline previews of the game's synthesized music and sound effects (WebAudio OfflineAudioContext in
headless Chromium) to dist/aide/*.wav, so they can be heard on the tablet without playing.

Usage: .venv/bin/python tools/sons.py   (run python3 tools/build.py first)
Writes stereo dist/aide/musique-<air>.wav (titre, RC, 1, 2, -1, reine, roi, fin) and dist/aide/bruitages.wav (every sound
effect, one every 0.9 s), plus dist/aide/sons.html, a page that lists them with players.
"""
import base64
import pathlib
import sys

from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
aide = root / "dist/aide"
aide.mkdir(parents=True, exist_ok=True)
AIRS = [("titre", 45, "Écran titre (ré majeur, 72 : célesta, cordes, harpe)"),
        ("RC", 45, "Rez-de-chaussée : thème du palais (fa majeur, 86 : flûte, harpe, cordes)"),
        ("1", 42, "Étage 1 : le thème, plus clair (la majeur, 94 : célesta, flûte, marimba, chœur)"),
        ("2", 45, "Étage 2 : le thème, solennel (mi bémol, 76 : hautbois, cordes, cors, timbale)"),
        ("-1", 45, "Étage -1, la cave (ré dorien, 64 : flûte grave, chœur, écho)"),
        ("reine", 36, "Combat contre la reine (mi mineur, 112 : cordes, pizzicati, chœur)"),
        ("roi", 43, "Combat contre le roi : son air à lui (do mineur, 92 : cuivres, timbales, harpe)"),
        ("fin", 19, "Fanfare de fin (do majeur, 96)"), ("bruitages", 33, "Tous les bruitages")]
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium")
    pg = b.new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto((root / "dist/index.html").as_uri())
    pg.wait_for_timeout(1000)
    rows = []
    for name, sec, label in AIRS:
        r = pg.evaluate(f"window.__palaisTest.renderWav({name!r}, {sec})")
        fn = "bruitages.wav" if name == "bruitages" else f"musique-{name}.wav"
        (aide / fn).write_bytes(base64.b64decode(r["wav"]))
        print(f"{fn} : {sec} s, crête {r['peak']:.2f}, RMS {r['rms']:.1f} dBFS")
        rows.append(f'<li><b>{label}</b><br><audio controls preload="none" src="{fn}"></audio></li>')
    b.close()
(aide / "sons.html").write_text(
    '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>Sons du palais</title><style>body{font-family:sans-serif;background:#16121c;color:#eee;padding:16px}'
    'li{margin:0 0 16px}audio{width:100%;max-width:420px}</style><h1>Sons et musique du palais</h1>'
    '<p>Tout est synthétisé dans le jeu (aucun fichier de son) : airs originaux, dans l\'esprit des RPG Super Nintendo '
    '(instruments doux, écho). Ces aperçus sont rendus par tools/sons.py ; mieux avec un casque.</p><ul>'
    + "".join(rows) + "</ul>", encoding="utf-8")
print("erreurs JS :", errors or "aucune")
sys.exit(1 if errors else 0)
