#!/usr/bin/env python3
"""Capture the built game in headless Chromium, phone-sized, and report JS errors.

Usage: .venv/bin/python tools/shot.py [out.png] [--size 390x780] [--click JOUER] [--keys "Enter,ArrowRight*20,Space"]
       [--query "palais=2"] [--eval "window.__palaisTest.give('coeur-entier')"] [--pre-eval "..."]
--query adds ?palais=2 (etc.) to the page URL; --eval runs JavaScript after the keys, before the capture.
Keys are pressed in order after load; "Key*N" holds the key for N frames (~16 ms each);
"Key+" presses the key and keeps it held until the capture (e.g. "Space+" to show the robot charging).
"wait*N" just waits N frames.
Exit code 1 if the page threw any JavaScript error.
"""
import argparse
import pathlib
import sys

from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?", default=str(root / "shots/jeu.png"))
ap.add_argument("--size", default="390x780")
ap.add_argument("--keys", default="")
ap.add_argument("--click", default="", help='click the button with this text first, e.g. "JOUER"')
ap.add_argument("--wait", type=int, default=1200, help="ms to wait after load")
ap.add_argument("--query", default="", help='URL query without "?", e.g. "palais=2" or "palais=2&heros=bonnet-vert"')
ap.add_argument("--eval", default="", help="JavaScript run after the keys, before the capture")
ap.add_argument("--pre-eval", default="", help="JavaScript run before the keys (after --click), e.g. give an item")
a = ap.parse_args()
w, h = (int(v) for v in a.size.split("x"))
out = pathlib.Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium")
    pg = b.new_page(viewport={"width": w, "height": h}, has_touch=True)
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
    pg.goto((root / "dist/index.html").as_uri() + ("?" + a.query if a.query else ""))
    pg.wait_for_timeout(a.wait)
    if a.click:
        pg.get_by_text(a.click, exact=True).first.click()
        pg.wait_for_timeout(300)
    if a.pre_eval:
        pg.evaluate(a.pre_eval)
        pg.wait_for_timeout(100)
    for k in filter(None, a.keys.split(",")):
        name, _, n = k.partition("*")
        if name == "wait":
            pg.wait_for_timeout(16 * int(n or 1))
            continue
        if name.endswith("+") and len(name) > 1:
            pg.keyboard.down(name[:-1])
        elif n:
            pg.keyboard.down(name)
            pg.wait_for_timeout(16 * int(n))
            pg.keyboard.up(name)
        else:
            pg.keyboard.press(name)
        pg.wait_for_timeout(100)
    if a.eval:
        pg.evaluate(a.eval)
        pg.wait_for_timeout(300)
    pg.screenshot(path=str(out))
    b.close()

print(f"capture : {out}")
print("erreurs JS :", errors or "aucune")
sys.exit(1 if errors else 0)
