#!/usr/bin/env python3
"""Load dist/manette.html with a fake standard gamepad and screenshot it.

Usage: .venv/bin/python tools/test_manette.py [out.png]
Fakes navigator.getGamepads (button 0 pressed, axis 0 at 0.8) and fires gamepadconnected.
Exit code 1 on any JavaScript error or if the page does not show the fake pad.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root / "shots/manette.png")
out.parent.mkdir(parents=True, exist_ok=True)

FAKE = """
(() => {
  const buttons = Array.from({length: 17}, (_, i) => ({pressed: i === 0, touched: i === 0, value: i === 0 ? 1 : 0}));
  buttons[7] = {pressed: false, touched: true, value: 0.4};  // half-pulled right trigger
  const pad = {id: "8BitDo Ultimate (faux, Playwright)", index: 0, connected: true, mapping: "standard",
               timestamp: 0, buttons, axes: [0.8, 0, 0, 0]};
  navigator.getGamepads = () => [pad, null, null, null];
  window.addEventListener("load", () => {
    const e = new Event("gamepadconnected");
    e.gamepad = pad;
    window.dispatchEvent(e);
  });
})();
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium")
    pg = b.new_page(viewport={"width": 1200, "height": 800})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
    pg.add_init_script(FAKE)
    pg.goto((root / "dist/manette.html").as_uri())
    pg.wait_for_timeout(800)
    checks = {
        "attente masquée": pg.eval_on_selector("#wait", "e => e.style.display === 'none'"),
        "id affiché": "8BitDo" in pg.inner_text(".pad .id"),
        "bouton 0 allumé": pg.eval_on_selector_all(".btns .b", "l => l[0].classList.contains('on')"),
        "dessin : bas allumé": pg.eval_on_selector('svg [data-i="0"]', "e => e.getAttribute('class') === 'k on'"),
        "axe 0 = 0.80": "0.80" in pg.inner_text(".axes"),
        "journal : bouton 0 appuyé": "bouton 0 (bas) appuyé" in pg.inner_text("#log"),
        "journal : connectée": "connectée" in pg.inner_text("#log"),
    }
    pg.click("#copy")
    pg.wait_for_timeout(200)
    checks["relevé contient id + mapping"] = ("mapping : standard" in pg.input_value("#report")
                                             and "8BitDo" in pg.input_value("#report"))
    pg.screenshot(path=str(out), full_page=True)
    b.close()

for k, v in checks.items():
    print(("OK   " if v else "ÉCHEC") + " " + k)
print(f"capture : {out}")
print("erreurs JS :", errors or "aucune")
sys.exit(1 if errors or not all(checks.values()) else 0)
