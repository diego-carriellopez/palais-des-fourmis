#!/usr/bin/env python3
"""Generate the installable-app icons (PWA) from the game's own sprites.

Usage: .venv/bin/python tools/make_icons.py
Renders src/sprites.js in headless Chromium (Playwright) and writes, in src/icons/:
  icon-192.png, icon-512.png            (purpose "any": Bonnet-Vert on the ground-floor tiles)
  icon-maskable-512.png                 (purpose "maskable": hero inside the 80 % safe circle)
Each sprite pixel becomes an integer square of pixels (no smoothing). tools/build.py copies src/icons/ to
dist/icons/; run this script again only when the hero or floor sprites change.
"""
import base64
import pathlib

from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
out = root / "src/icons"
out.mkdir(parents=True, exist_ok=True)
sprites = (root / "src/sprites.js").read_text(encoding="utf-8")

JS = """
([size, s]) => {
  const A = PalaisArt.buildArt();
  const c = document.createElement('canvas'); c.width = c.height = size;
  const x = c.getContext('2d'); x.imageSmoothingEnabled = false;
  const t = 32 * s, o = Math.round(size / 2 - t / 2);      /* tile grid aligned on the centred hero */
  let n = 0;
  for (let ty = o - t * Math.ceil(o / t); ty < size; ty += t)
    for (let tx = o - t * Math.ceil(o / t); tx < size; tx += t)
      x.drawImage(A.floor.o[(n++ * 7 + (tx + ty) / t) & 3], tx, ty, t, t);
  /* soft dark edge so the icon reads on any launcher background */
  const g = x.createRadialGradient(size/2, size/2, size*0.25, size/2, size/2, size*0.75);
  g.addColorStop(0, 'rgba(13,11,16,0)'); g.addColorStop(1, 'rgba(13,11,16,.55)');
  x.fillStyle = g; x.fillRect(0, 0, size, size);
  /* shadow then hero, feet on the tile */
  x.fillStyle = 'rgba(0,0,0,.35)';
  x.beginPath(); x.ellipse(size/2, o + 29.5 * s, 9 * s, 2.5 * s, 0, 0, 7); x.fill();
  x.drawImage(A.hero.stand.d, o, o, t, t);
  return c.toDataURL('image/png');
}
"""

ICONS = [("icon-192.png", 192, 4), ("icon-512.png", 512, 11), ("icon-maskable-512.png", 512, 8)]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium")
    pg = b.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.set_content("<!DOCTYPE html><meta charset=utf-8><script>" + sprites + "</script>")
    for name, size, scale in ICONS:
        url = pg.evaluate(JS, [size, scale])
        (out / name).write_bytes(base64.b64decode(url.split(",", 1)[1]))
        print(f"écrit {out / name}")
    b.close()
if errors:
    raise SystemExit("erreurs JS : " + "; ".join(errors))
