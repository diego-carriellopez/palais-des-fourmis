#!/usr/bin/env python3
"""Automatic test of the installable app (PWA) and of the unified input layer (keyboard, touch, gamepad).

Usage: .venv/bin/python tools/test_input.py [--url https://<pi-hostname>:8443/] [--shots shots/]
Default URL: http://127.0.0.1:8080/ (palais.service; localhost counts as a secure context for the service worker).
Run python3 tools/build.py first. Exit code 1 on any failed check or JavaScript error.

1. PWA: content types of the manifest and sw.js, manifest and installability errors (Chrome DevTools protocol),
   service worker controlling the page, and the page reloading OFFLINE after a first visit.
2. Fake gamepad (navigator.getGamepads replaced, gamepadconnected fired, standard mapping, 8BitDo-like id with
   20 buttons so extra buttons past index 16 are present): JOUER, stick (with dead zone), d-pad, sword, item,
   item cycling (left button and triggers), pause / REPRENDRE with Start and with the bottom button, REPRENDRE
   after death, touch controls hidden while the pad is in use and shown again on a tap, non-standard warning.
3. Keyboard and touch non-regression, no JS error at 390x780 (is_mobile) and 1200x800.
4. End screen (via window.__palaisTest.fin()): CONTINUER À EXPLORER first and selected, REJOUER second; continuing
   by pad, keyboard (held Enter with key repeat) and touch keeps the inventory, swings no sword, never re-shows the
   end screen; REJOUER reloads.
5. Step 6 (map, item menu, magic): map screen opened/closed by the "Carte" HUD chip, key M and gamepad button 3
   (top), floor tabs by d-pad, stick, triggers, arrow keys and touch, game frozen while the map is open, map from
   the pause and back to the pause, item menu of the pause by pad / keyboard / touch, magic refilling alone only up
   to half (potion beyond), mini-map present and drawn, not overlapping the other HUD chips or the touch controls
   (390x780, 1200x800, tablet landscape 1280x800 and portrait 800x1280), discovery of rooms; no JS error.
6. Step 7, save (localStorage): title with JOUER only when there is no save; touching the save point before the
   queen (floor 1, 17,3) saves and becomes the respawn point; reload -> CONTINUER (selected) / NOUVELLE PARTIE;
   CONTINUER by keyboard, pad and touch restores inventory, hearts, opened chest, map, play time, at the save point;
   death respawns at the last save point and resets a wounded queen to full health; NOUVELLE PARTIE asks first
   (NON, RETOUR selected), NON keeps the save, OUI erases it (pad, keyboard, touch); corrupt, foreign or wrong-version
   data is ignored (JOUER) and odd values inside a valid save do not break the game; the end state survives a
   reload (the end screen never comes back); pause writes the save.
7. Step 7, sound (WebAudio, checked through window.__palaisTest.audio(): context state, current tune, notes and
   effects scheduled): no AudioContext before a gesture; title / floor / cave / queen / king / end tunes; pause lowers the
   music; the Son control (key N, HUD button by touch, SON button of the pause by gamepad, one press = one step)
   cycles all / no music / mute, mute silences everything, the choice survives a reload; a gamepad press as first
   gesture starts the sound or asks for a tap; no audio error.
8. Palais 2, steps 3-4 (held attack button, L-1): Bonnet-Vert unchanged when the button is held (one sword swing,
   no ball); L-1 (test room ?palais=essai&heros=l-1) with 10 hearts, no bow, TIR button; keyboard: tap = small ball (1 damage),
   at most 3 small balls, hold ~1.2 s then release = charged ball (3 damage), early release = nothing more, walking
   while charging, capsule = 3 balls in a fan, charged ball through two ants; a key still held when the pause
   closes does not charge until released; gamepad (bottom button held, same lock after the pause); touch (TIR held
   through the Chrome DevTools touch events, same lock after the pause); no JS error. Runs in the test room
   data/essai-p2/ (?palais=essai), not in the real palais 2.
9. Palais 2, steps 5-6 (real map data/palais-2/): start at 40,4 on floor 1, yellow doors closed and black door in front
   of the scorpion king; green scorpion (3 HP) killed by 3 small balls; pink scorpion spits poison (1 heart) and keeps
   its distance; spikes cycle and hurt 1 heart only when out; both yellow doors open when every basement scorpion is
   dead (not before), message, still open after CONTINUER; the hole drops to -1 40,22 without damage, one way; the
   scorpion king (50 HP) loses 1 HP per small ball, attacks, is back to 50 HP after the hero's death, drops a heart
   container and the jewel, jewel -> teleport to the entrance -> "Bravo ! ... 2 bijoux sur 3"; Bonnet-Vert's sword
   kills a scorpion and hurts the king; ground item (capsule in its hideout) picked up by walking on it.
   Bonnet-Vert starts the palais 2 with 10 hearts; the end screen counts the jewels really won (palais 2 alone: 1).
   Violet door 1 45,20 of palais 2: entering the enemy-free cell 45,21 does not close it, the hero can get out;
   palais 1: the queen's violet door (1 20,3) still closes behind the hero.
10. Palais 2, step 7: with no URL parameter, JOUER opens the palace choice (palais 1 and 2, never the test room, jewel
   of each palace lit when won) then the hero choice (sprite + one line), by keyboard, gamepad and touch; the choice
   reloads with ?palais=&heros=; a direct URL skips the choice; the page without parameter offers CONTINUER for the
   last couple played; palais 2: 10 tries next to the hearts, a death costs one (saved), the last one shows
   "Plus d'essais !", erases the palais 2 save and restarts it; palais 1 has no tries; Bonnet-Vert has 10 hearts in
   palais 2 (6 in palais 1); jewels: palais 1 alone = "1 bijou sur 3", then palais 2 = "2 bijoux sur 3".
"""
import argparse
import json
import pathlib
import sys
import urllib.request
import ssl
import tempfile

from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://127.0.0.1:8080/")
ap.add_argument("--shots", default=str(root / "shots"))
a = ap.parse_args()
URL = a.url if a.url.endswith("/") else a.url + "/"
shots = pathlib.Path(a.shots)
shots.mkdir(parents=True, exist_ok=True)

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("OK   " if ok else "ÉCHEC") + " " + name + (f"  ({detail})" if detail and not ok else ""))


FAKE = """
(() => {
  const mk = () => ({pressed: false, touched: false, value: 0});
  window.__pad = {id: '8BitDo Ultimate 2 (faux, Playwright)', index: 0, connected: true, mapping: '__MAPPING__',
                  timestamp: 0, buttons: Array.from({length: 20}, mk), axes: [0, 0, 0, 0]};
  window.__padOn = false;
  navigator.getGamepads = () => [window.__padOn ? window.__pad : null, null, null, null];
  window.__connect = () => { window.__padOn = true; const e = new Event('gamepadconnected'); e.gamepad = window.__pad; dispatchEvent(e); };
  window.__disconnect = () => { window.__padOn = false; const e = new Event('gamepaddisconnected'); e.gamepad = window.__pad; dispatchEvent(e); };
  window.__btn = (i, on) => { const b = window.__pad.buttons[i]; b.pressed = on; b.touched = on; b.value = on ? 1 : 0; };
  window.__axes = (x, y) => { window.__pad.axes[0] = x; window.__pad.axes[1] = y; };
})();
"""


def new_page(browser, w, h, mobile, mapping="standard", query="palais=1"):
    # par défaut ?palais=1 : URL directe, l'écran titre part tout de suite (sans l'écran de choix, testé en section 10)
    ctx = browser.new_context(viewport={"width": w, "height": h}, has_touch=True, is_mobile=mobile,
                              ignore_https_errors=True)
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
    pg.add_init_script(FAKE.replace("__MAPPING__", mapping))
    pg.goto(URL + ("?" + query if query else ""))
    pg.wait_for_timeout(1200)
    return ctx, pg, errors


def st(pg):
    return pg.evaluate("window.__palaisTest.state()")


def press(pg, i, hold=80):
    pg.evaluate(f"__btn({i}, true)")
    pg.wait_for_timeout(hold)
    pg.evaluate(f"__btn({i}, false)")
    pg.wait_for_timeout(80)


def end_screen(pg, label):
    """Bring the palace to its end (test helper), wait for the teleport (2.5 s) and the end screen."""
    pg.evaluate("window.__palaisTest.hurt()")
    pg.evaluate("window.__palaisTest.fin()")
    pg.wait_for_timeout(3200)
    # Pi chargé : le jeu peut tourner à moins de 20 images/s (pas de temps plafonné) ; on attend l'écran de fin,
    # puis la garde de 0,35 s des menus
    for _ in range(40):
        if st(pg)["mode"] == "win":
            break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(400)
    s = st(pg)
    check(f"{label} : écran de fin, CONTINUER À EXPLORER puis REJOUER",
          s["mode"] == "win" and s["menu"] == ["CONTINUER À EXPLORER", "REJOUER"], json.dumps(s["menu"]))
    check(f"{label} : CONTINUER À EXPLORER choisi par défaut", s["menuSel"] == 0)
    check(f"{label} : bijou compté", s["bijou"] >= 1, json.dumps(s))
    return s  # état figé par l'écran de fin : la suite doit le retrouver tel quel


def after_continue(pg, label, before):
    s = st(pg)
    check(f"{label} : retour au jeu (mode play)", s["mode"] == "play", s["mode"])
    check(f"{label} : pas de coup d'épée en fermant l'écran", s["cd"] == 0, str(s["cd"]))
    check(f"{label} : objets, cœurs, clés, pièces et temps gardés, bijou compté, boss vaincus",
          all(s[k] == before[k] for k in ("bomb", "hp", "key", "coin", "floor")) and s["bijou"] >= 1
          and s["time"] >= before["time"] and s["bossesDead"] >= before["bossesDead"] >= 2, json.dumps([before, s]))
    pg.evaluate("window.__palaisTest.fin()")
    pg.wait_for_timeout(3000)
    check(f"{label} : l'écran de fin ne revient pas", st(pg)["mode"] == "play" and pg.is_hidden("#overlay"))
    check(f"{label} : le temps de jeu continue", st(pg)["time"] > s["time"] + 2)


def tap_dpad(pg, i):
    pg.evaluate(f"__btn({i}, true)")
    pg.wait_for_timeout(60)
    pg.evaluate(f"__btn({i}, false)")
    pg.wait_for_timeout(80)


def rect(pg, sel):
    return pg.eval_on_selector(sel, "e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }")


def inter(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def visible(pg, sel):
    return pg.eval_on_selector(sel, "e => getComputedStyle(e).display !== 'none'")


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium")

    # ---------- 1. PWA ----------
    print("== application installable (PWA) :", URL)
    sslctx = ssl.create_default_context()
    sslctx.check_hostname = False
    sslctx.verify_mode = ssl.CERT_NONE
    for path, want in [("manifest.webmanifest", "application/manifest+json"), ("sw.js", "javascript"),
                       ("icons/icon-512.png", "image/png"), ("icons/icon-maskable-512.png", "image/png")]:
        try:
            with urllib.request.urlopen(URL + path, context=sslctx, timeout=10) as r:
                ct = r.headers.get("Content-Type", "")
            check(f"type de {path} : {ct}", want in ct, ct)
        except Exception as e:  # noqa: BLE001
            check(f"{path} servi", False, str(e))

    # profil persistant (pas de navigation privée : Chrome n'y propose pas l'installation)
    tmp = tempfile.TemporaryDirectory()
    ctx = p.chromium.launch_persistent_context(tmp.name, executable_path="/usr/bin/chromium",
                                               viewport={"width": 1200, "height": 800}, ignore_https_errors=True)
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
    pg.goto(URL)
    pg.wait_for_timeout(1200)
    cdp = ctx.new_cdp_session(pg)
    man = cdp.send("Page.getAppManifest")
    check("manifest lu sans erreur", man.get("url") and not man.get("errors"), json.dumps(man.get("errors")))
    data = json.loads(man.get("data") or "{}")
    check("manifest : nom, display fullscreen, 3 icônes",
          data.get("name") == "Palais des fourmis" and data.get("display") == "fullscreen"
          and len(data.get("icons", [])) == 3)
    pg.evaluate("navigator.serviceWorker.ready")
    pg.reload()
    pg.wait_for_timeout(800)
    check("service worker actif et maître de la page",
          pg.evaluate("!!(navigator.serviceWorker && navigator.serviceWorker.controller)"))
    try:
        inst = cdp.send("Page.getInstallabilityErrors")
        errs = inst.get("installabilityErrors", [])
        check("installable (aucune erreur d'installabilité)", not errs, json.dumps(errs))
    except Exception as e:  # noqa: BLE001
        print("info : Page.getInstallabilityErrors indisponible :", e)
    build = st(pg)["build"]
    sw_ver = urllib.request.urlopen(URL + "sw.js", context=sslctx, timeout=10).read().decode()
    check(f"version du jeu ({build}) = version du service worker", f"'{build}'" in sw_ver)
    pg.evaluate("fetch('aide/entree.jpg').then(r => r.blob())")
    pg.wait_for_timeout(300)
    keys = pg.evaluate("caches.keys().then(ks => Promise.all(ks.map(k => caches.open(k).then(c => c.keys()))))"
                       ".then(ll => ll.flat().map(r => new URL(r.url).pathname))")
    check("cache = coquille du jeu (manette.html oui, aide/ non)",
          any(k.endswith("/manette.html") for k in keys) and not any("/aide/" in k for k in keys), json.dumps(keys))
    ctx.set_offline(True)
    pg.reload()
    pg.wait_for_timeout(1500)
    check("page rechargée HORS LIGNE : écran titre", "JOUER" in pg.inner_text("#card"))
    check("hors ligne : police pixel embarquée chargée",
          pg.evaluate("document.fonts.check(\"12px 'Press Start 2P'\")"))
    pg.screenshot(path=str(shots / "test-hors-ligne.png"))
    pg.goto(URL + "aide/style.html")
    pg.wait_for_timeout(800)
    check("hors ligne : page d'aide jamais vue = « Hors ligne »", "Hors ligne" in pg.inner_text("body"))
    pg.goto(URL + "index.html")
    pg.wait_for_timeout(1200)
    check("hors ligne : index.html = écran titre", "JOUER" in pg.inner_text("#card"))
    ctx.set_offline(False)
    offline_errors = [e for e in errors if "ERR_INTERNET_DISCONNECTED" not in e and not ("Failed to load resource" in e and "503" in e)]
    check("aucune erreur JS (PWA)", not offline_errors, "; ".join(offline_errors))
    ctx.close()
    tmp.cleanup()

    # ---------- 2. manette ----------
    for (w, h, mobile) in [(390, 780, True), (1200, 800, False)]:
        print(f"== manette, {w}x{h}{' mobile' if mobile else ''}")
        ctx, pg, errors = new_page(browser, w, h, mobile)
        pg.evaluate("__connect()")
        pg.wait_for_timeout(200)
        check("toast « Manette connectée »", "Manette connect" in pg.inner_text("#note"))
        check("appareil = manette", st(pg)["dev"] == "pad")
        check("commandes tactiles masquées, aide manette visible",
              not visible(pg, "#stick") and not visible(pg, "#atk") and visible(pg, "#padhint"))
        check("aide « bouton du bas : valider » sur l'écran titre", visible(pg, "#card .padonly"))
        pg.screenshot(path=str(shots / f"test-manette-titre-{w}.png"))
        press(pg, 0)
        pg.wait_for_timeout(200)
        check("JOUER au bouton du bas", st(pg)["mode"] == "play")
        s0 = st(pg)
        pg.evaluate("__axes(0, -0.2)")
        pg.wait_for_timeout(300)
        check("stick dans la zone morte (0,2) : immobile", abs(st(pg)["y"] - s0["y"]) < 0.5)
        pg.evaluate("__axes(0, -0.95)")
        pg.wait_for_timeout(500)
        pg.evaluate("__axes(0, 0)")
        s1 = st(pg)
        check("stick vers le haut : le héros monte", s1["y"] < s0["y"] - 10, f"{s0['y']} -> {s1['y']}")
        pg.evaluate("__btn(13, true)")
        pg.wait_for_timeout(300)
        pg.evaluate("__btn(13, false)")
        pg.wait_for_timeout(50)
        s2 = st(pg)
        check("croix vers le bas : le héros descend", s2["y"] > s1["y"] + 5, f"{s1['y']} -> {s2['y']}")
        press(pg, 0)
        check("bouton du bas : épée", st(pg)["cd"] > 0)
        pg.wait_for_timeout(350)  # pendant le coup d'épée (0,26 s), le jeu refuse l'objet
        pg.screenshot(path=str(shots / f"test-manette-jeu-{w}.png"))
        b0 = st(pg)["bomb"]
        press(pg, 1)
        pg.wait_for_timeout(100)
        check("bouton de droite : objet (bombe posée)", st(pg)["bomb"] == b0 - 1, f"{b0} -> {st(pg)['bomb']}")
        sel0 = st(pg)["sel"]
        press(pg, 2)
        sel1 = st(pg)["sel"]
        check("bouton de gauche : changer d'objet", sel1 != sel0)
        for trig in (4, 5, 6, 7):
            before = st(pg)["sel"]
            press(pg, trig)
            check(f"gâchette {trig} : changer d'objet", st(pg)["sel"] != before)
        press(pg, 17)
        press(pg, 19)
        check("boutons en plus (17, 19) ignorés sans erreur", st(pg)["mode"] == "play")
        press(pg, 9)
        check("Start : pause", st(pg)["mode"] == "pause")
        pg.screenshot(path=str(shots / f"test-manette-pause-{w}.png"))
        pg.wait_for_timeout(400)
        press(pg, 9)
        check("Start : reprendre", st(pg)["mode"] == "play")
        press(pg, 9)
        pg.wait_for_timeout(400)
        press(pg, 0)
        check("pause puis REPRENDRE au bouton du bas", st(pg)["mode"] == "play")
        pg.evaluate("__palaisTest.die()")
        pg.wait_for_timeout(450)
        check("mort : carte REPRENDRE", st(pg)["mode"] == "dead")
        press(pg, 0)
        check("REPRENDRE après la mort au bouton du bas", st(pg)["mode"] == "play")
        pg.touchscreen.tap(w // 2, h // 2)
        pg.wait_for_timeout(150)
        check("toucher l'écran réaffiche les commandes tactiles",
              st(pg)["dev"] == "touch" and visible(pg, "#stick") and visible(pg, "#atk"))
        pg.evaluate("__btn(14, true)")  # remet l'appareil sur la manette
        pg.wait_for_timeout(100)
        pg.evaluate("__btn(14, false)")
        pg.wait_for_timeout(400)
        before = end_screen(pg, "manette, fin")
        pg.screenshot(path=str(shots / f"test-manette-fin-{w}.png"))
        pg.evaluate("__btn(13, true)")  # croix bas : REJOUER choisi, croix haut : retour à CONTINUER
        pg.wait_for_timeout(100)
        pg.evaluate("__btn(13, false)")
        pg.wait_for_timeout(100)
        check("manette, fin : croix vers le bas choisit REJOUER", st(pg)["menuSel"] == 1)
        pg.evaluate("__btn(12, true)")
        pg.wait_for_timeout(100)
        pg.evaluate("__btn(12, false)")
        pg.wait_for_timeout(100)
        check("manette, fin : croix vers le haut revient sur CONTINUER", st(pg)["menuSel"] == 0)
        pg.evaluate("__btn(0, true)")  # bouton du bas tenu : une pression = une action
        pg.wait_for_timeout(300)
        after_hold = st(pg)
        pg.evaluate("__btn(0, false)")
        pg.wait_for_timeout(80)
        check("manette, fin : bouton du bas tenu, pas de coup d'épée", after_hold["mode"] == "play" and after_hold["cd"] == 0)
        after_continue(pg, "manette, fin", before)
        pg.evaluate("__disconnect()")
        pg.wait_for_timeout(150)
        check("manette déconnectée : pause et message",
              st(pg)["mode"] == "pause" and "connect" in pg.inner_text("#note"))
        check(f"aucune erreur JS (manette {w}x{h})", not errors, "; ".join(errors))
        ctx.close()

    print("== manette non standard")
    ctx, pg, errors = new_page(browser, 1200, 800, False, mapping="")
    pg.evaluate("__connect()")
    pg.wait_for_timeout(200)
    check("avertissement « non standard »", "non standard" in pg.inner_text("#note"))
    press(pg, 0)
    pg.wait_for_timeout(200)
    check("repli : JOUER au bouton 0", st(pg)["mode"] == "play")
    check("aucune erreur JS (non standard)", not errors, "; ".join(errors))
    ctx.close()

    # ---------- 3. clavier et tactile ----------
    print("== clavier, 1200x800")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    check("Entrée : JOUER", st(pg)["mode"] == "play")
    s0 = st(pg)
    pg.keyboard.down("ArrowUp")
    pg.wait_for_timeout(400)
    pg.keyboard.up("ArrowUp")
    check("flèche haut : le héros monte", st(pg)["y"] < s0["y"] - 10)
    pg.keyboard.press("Space")
    check("Espace : épée", st(pg)["cd"] > 0)
    pg.wait_for_timeout(350)
    b0 = st(pg)["bomb"]
    pg.keyboard.press("KeyE")
    pg.wait_for_timeout(100)
    check("E : objet", st(pg)["bomb"] == b0 - 1)
    sel0 = st(pg)["sel"]
    pg.keyboard.press("KeyR")
    check("R : changer d'objet", st(pg)["sel"] != sel0)
    pg.keyboard.press("Escape")
    check("Échap : pause", st(pg)["mode"] == "pause")
    pg.keyboard.press("Escape")
    check("Échap : reprendre", st(pg)["mode"] == "play")
    pg.keyboard.press("KeyP")
    pg.wait_for_timeout(400)
    pg.keyboard.press("Enter")
    check("P puis Entrée (REPRENDRE)", st(pg)["mode"] == "play")
    # une bulle de la reine ou du roi survit à la pause : cachée pendant, réaffichée après avec le temps restant
    pg.evaluate("window.__palaisTest.say('Test de bulle')")
    pg.wait_for_timeout(300)
    pg.keyboard.press("Escape")
    say_pause = pg.evaluate("({on: document.getElementById('say').classList.contains('on'), t: window.__palaisTest.sayT()})")
    pg.wait_for_timeout(600)
    t_pause = pg.evaluate("window.__palaisTest.sayT()")
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(100)
    say_back = pg.evaluate("({on: document.getElementById('say').classList.contains('on'), t: window.__palaisTest.sayT()})")
    check("bulle cachée pendant la pause, temps gelé",
          not say_pause["on"] and say_pause["t"] > 2 and t_pause == say_pause["t"], json.dumps([say_pause, t_pause]))
    check("bulle réaffichée à la reprise", say_back["on"] and 0 < say_back["t"] < say_pause["t"], json.dumps(say_back))
    pg.evaluate("window.__palaisTest.die()")
    check("la mort efface la bulle", pg.evaluate("window.__palaisTest.sayT() === 0 && !document.getElementById('say').classList.contains('on')"))
    pg.wait_for_timeout(450)
    pg.keyboard.press("Enter")  # REPRENDRE après la mort
    pg.wait_for_timeout(450)
    before = end_screen(pg, "clavier, fin")
    pg.keyboard.press("ArrowDown")
    check("clavier, fin : flèche bas choisit REJOUER", st(pg)["menuSel"] == 1)
    pg.keyboard.press("ArrowUp")
    check("clavier, fin : flèche haut revient sur CONTINUER", st(pg)["menuSel"] == 0)
    pg.keyboard.down("Enter")
    pg.wait_for_timeout(50)
    # répétition automatique de la touche tenue (Playwright n'en envoie pas) : pas de coup d'épée
    pg.evaluate("for (let k = 0; k < 3; k++) dispatchEvent(new KeyboardEvent('keydown', {code: 'Enter', key: 'Enter', repeat: true}))")
    pg.wait_for_timeout(50)
    pg.keyboard.up("Enter")
    after_continue(pg, "clavier, fin", before)
    pg.keyboard.press("Space")
    check("clavier, fin : ensuite Espace refrappe", st(pg)["cd"] > 0)
    # REJOUER recharge la page
    pg.wait_for_timeout(400)
    ctx2, pg2, err2 = new_page(browser, 1200, 800, False)
    pg2.keyboard.press("Enter")
    pg2.wait_for_timeout(200)
    end_screen(pg2, "clavier, REJOUER")
    pg2.keyboard.press("ArrowDown")
    with pg2.expect_navigation():
        pg2.keyboard.press("Enter")
    pg2.wait_for_timeout(1200)
    check("clavier, REJOUER : la page recharge (écran titre)", st(pg2)["mode"] == "title")
    check("aucune erreur JS (REJOUER)", not err2, "; ".join(err2))
    ctx2.close()
    check("aucune erreur JS (clavier)", not errors, "; ".join(errors))
    ctx.close()

    print("== tactile, 390x780 mobile")
    ctx, pg, errors = new_page(browser, 390, 780, True)
    pg.get_by_text("JOUER", exact=True).first.tap()
    pg.wait_for_timeout(200)
    check("tap JOUER", st(pg)["mode"] == "play")
    check("commandes tactiles visibles", visible(pg, "#stick") and visible(pg, "#atk"))
    s0 = st(pg)
    r = pg.eval_on_selector("#stick", "e => { const b = e.getBoundingClientRect(); return [b.x + b.width/2, b.y + b.height/2]; }")
    pg.mouse.move(r[0], r[1])
    pg.mouse.down()
    pg.mouse.move(r[0], r[1] - 50, steps=4)
    pg.wait_for_timeout(400)
    pg.mouse.up()
    check("joystick tactile : le héros monte", st(pg)["y"] < s0["y"] - 10)
    pg.locator("#atk").tap()
    check("bouton ÉPÉE", st(pg)["cd"] > 0)
    pg.wait_for_timeout(350)
    b0 = st(pg)["bomb"]
    pg.locator("#slot").tap()
    pg.wait_for_timeout(100)
    check("bouton objet", st(pg)["bomb"] == b0 - 1)
    sel0 = st(pg)["sel"]
    pg.locator("#cyc").tap()
    check("bouton changer d'objet", st(pg)["sel"] != sel0)
    pg.locator("#pzb").tap()
    check("bouton Pause", st(pg)["mode"] == "pause")
    pg.screenshot(path=str(shots / "test-tactile-pause-390.png"))
    pg.get_by_text("REPRENDRE", exact=True).first.tap()
    check("tap REPRENDRE", st(pg)["mode"] == "play")
    before = end_screen(pg, "tactile, fin")
    pg.screenshot(path=str(shots / "test-tactile-fin-390.png"))
    pg.get_by_text("CONTINUER À EXPLORER", exact=True).first.tap()
    pg.wait_for_timeout(100)
    after_continue(pg, "tactile, fin", before)
    check("aucune erreur JS (tactile)", not errors, "; ".join(errors))
    ctx.close()

    # ---------- 5. étape 6 : carte, menu des objets, magie ----------
    print("== carte et objets, manette 1200x800")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.evaluate("__connect()")
    pg.wait_for_timeout(200)
    press(pg, 0)
    pg.wait_for_timeout(200)
    check("JOUER", st(pg)["mode"] == "play")
    seen0 = st(pg)["seen"]["RC"]
    pg.evaluate("__axes(0, -0.95)")
    pg.wait_for_timeout(1300)
    pg.evaluate("__axes(0, 0)")
    pg.wait_for_timeout(100)
    check("découverte : entrer dans le hall ajoute une salle visitée", st(pg)["seen"]["RC"] > seen0,
          f"{seen0} -> {st(pg)['seen']['RC']}")
    press(pg, 3)
    s = st(pg)
    check("bouton du haut (3) : écran Carte, onglet de l'étage courant", s["mode"] == "map" and s["mapF"] == s["floor"] == "RC",
          json.dumps([s["mode"], s["mapF"]]))
    check("carte : plan dessiné (canvas)", s["mapScale"] >= 2 and pg.evaluate(
        "(() => { const c = document.getElementById('mapcv'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;"
        " let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n > 100; })()"))
    t0, x0 = s["time"], s["x"]
    pg.evaluate("__axes(0.95, 0)")
    pg.wait_for_timeout(120)
    pg.evaluate("__axes(0, 0)")
    pg.wait_for_timeout(500)
    s = st(pg)
    check("carte : stick vers la droite = étage suivant (1)", s["mapF"] == "1", str(s["mapF"]))
    check("carte : jeu figé (temps et héros immobiles)", s["time"] == t0 and s["x"] == x0, json.dumps([t0, s["time"], x0, s["x"]]))
    check("carte : étage pas encore visité = message", visible(pg, "#mapnone"))
    tap_dpad(pg, 14)
    check("carte : croix gauche = étage précédent (RC)", st(pg)["mapF"] == "RC")
    press(pg, 4)
    check("carte : gâchette gauche (4) = étage précédent (-1)", st(pg)["mapF"] == "-1")
    press(pg, 4)
    check("carte : on fait le tour (-1 -> 2)", st(pg)["mapF"] == "2")
    press(pg, 7)
    check("carte : gâchette droite (7) = étage suivant (2 -> -1)", st(pg)["mapF"] == "-1")
    pg.screenshot(path=str(shots / "test-carte-manette-1200.png"))
    press(pg, 3)
    check("bouton du haut : ferme la carte (retour au jeu)", st(pg)["mode"] == "play" and pg.is_hidden("#overlay"))
    press(pg, 3)
    pg.evaluate("__btn(9, true)")
    pg.wait_for_timeout(250)
    s = st(pg)
    pg.evaluate("__btn(9, false)")
    pg.wait_for_timeout(80)
    check("carte : Start ferme la carte et ouvre la pause (une seule action)",
          s["mode"] == "pause" and s["cd"] == 0 and s["bomb"] == 8 and s["menu"][s["menuSel"]] == "REPRENDRE",
          json.dumps([s["mode"], s["cd"], s["menuSel"]]))
    pg.wait_for_timeout(400)
    press(pg, 9)
    check("puis Start : reprendre", st(pg)["mode"] == "play")
    for btn, name in ((1, "bouton de droite"), (0, "bouton du bas")):
        press(pg, 3)
        pg.evaluate(f"__btn({btn}, true)")
        pg.wait_for_timeout(250)
        s = st(pg)
        pg.evaluate(f"__btn({btn}, false)")
        pg.wait_for_timeout(80)
        check(f"carte : {name} ferme, une pression = une action (ni épée, ni objet)",
              s["mode"] == "play" and s["cd"] == 0 and s["bomb"] == 8, json.dumps([s["mode"], s["cd"], s["bomb"]]))
    # pause -> carte -> pause
    press(pg, 9)
    pg.wait_for_timeout(100)
    s = st(pg)
    check("pause : REPRENDRE choisi d'abord, objets, CARTE et SON présents",
          s["mode"] == "pause" and s["menu"][s["menuSel"]] == "REPRENDRE" and "CARTE" in s["menu"] and s["menu"][-1].startswith("SON : ")
          and len([m for m in s["menu"] if m not in ("REPRENDRE", "CARTE") and not m.startswith("SON : ")]) == len(s["items"]), json.dumps(s["menu"]))
    press(pg, 3)
    s = st(pg)
    check("pause : bouton du haut = carte (venue de la pause)", s["mode"] == "map" and s["mapFrom"] == "pause")
    press(pg, 3)
    s = st(pg)
    check("carte venue de la pause : fermer revient à la pause, sur CARTE",
          s["mode"] == "pause" and s["menu"][s["menuSel"]] == "CARTE", json.dumps([s["mode"], s["menuSel"]]))
    pg.wait_for_timeout(400)
    press(pg, 0)
    check("pause : CARTE au bouton du bas", st(pg)["mode"] == "map")
    press(pg, 9)
    s = st(pg)
    check("carte venue de la pause : Start revient à la pause", s["mode"] == "pause" and s["menu"][s["menuSel"]] == "CARTE")
    pg.wait_for_timeout(400)
    press(pg, 0)
    press(pg, 1)
    pg.wait_for_timeout(400)
    # menu des objets : l'arc en plus pour avoir 3 objets
    pg.evaluate("window.__palaisTest.give('arc')")
    pg.evaluate("__btn(9, false)")
    s = st(pg)
    check("pause retrouvée", s["mode"] == "pause", s["mode"])
    pg.evaluate("window.__palaisTest.state()")
    press(pg, 9)  # reprendre puis rouvrir pour avoir le menu à jour (arc)
    pg.wait_for_timeout(100)
    press(pg, 9)
    pg.wait_for_timeout(100)
    s = st(pg)
    check("menu des objets : bombe, arc, éclat", s["items"] == ["bomb", "arc", "eclat"], json.dumps(s["items"]))
    sel0 = s["sel"]
    tap_dpad(pg, 12)
    s = st(pg)
    check("croix haut : du bouton REPRENDRE à l'objet en cours", s["menuSel"] == sel0, json.dumps([s["menuSel"], sel0]))
    tap_dpad(pg, 15)
    tap_dpad(pg, 15)
    target = (sel0 + 2) % 3
    check("croix droite : objet suivant dans la ligne", st(pg)["menuSel"] == target, str(st(pg)["menuSel"]))
    pg.evaluate("__btn(0, true)")
    pg.wait_for_timeout(250)
    s = st(pg)
    pg.evaluate("__btn(0, false)")
    pg.wait_for_timeout(80)
    check("bouton du bas : choisit l'objet et reprend le jeu, sans coup d'épée",
          s["sel"] == target and s["mode"] == "play" and s["cd"] == 0, json.dumps([s["sel"], s["mode"], s["cd"]]))
    press(pg, 9)
    pg.wait_for_timeout(400)
    check("pause rouverte : objet choisi entouré (classe cur)",
          pg.eval_on_selector_all(".itm", "l => l.findIndex(b => b.classList.contains('cur'))") == target)
    press(pg, 5)
    check("pause : gâchette = changer d'objet, reste en pause", st(pg)["sel"] == (target + 1) % 3 and st(pg)["mode"] == "pause")
    pg.screenshot(path=str(shots / "test-objets-pause-1200.png"))
    check("pause rouverte : REPRENDRE choisi", st(pg)["menu"][st(pg)["menuSel"]] == "REPRENDRE")
    tap_dpad(pg, 12)
    tap_dpad(pg, 13)
    check("croix haut puis bas : des objets à REPRENDRE", st(pg)["menu"][st(pg)["menuSel"]] == "REPRENDRE")
    press(pg, 0)
    s = st(pg)
    check("REPRENDRE : l'objet choisi est celui du bouton objet", s["mode"] == "play" and s["sel"] == (target + 1) % 3)
    # carte ouverte, manette déconnectée : le jeu reste figé, le clavier ferme la carte
    press(pg, 3)
    pg.evaluate("__disconnect()")
    pg.wait_for_timeout(150)
    t0 = st(pg)["time"]
    pg.wait_for_timeout(300)
    check("carte + manette déconnectée : toujours figé", st(pg)["mode"] == "map" and st(pg)["time"] == t0)
    pg.keyboard.press("Escape")
    check("puis Échap ferme la carte", st(pg)["mode"] == "play")
    check("aucune erreur JS (carte, manette)", not errors, "; ".join(errors))
    ctx.close()

    print("== carte et objets, clavier 1200x800")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    pg.keyboard.press("KeyM")
    check("M : carte", st(pg)["mode"] == "map")
    pg.keyboard.press("ArrowRight")
    check("flèche droite : étage suivant", st(pg)["mapF"] == "1")
    pg.keyboard.press("ArrowLeft")
    pg.keyboard.press("ArrowLeft")
    check("flèche gauche : étage précédent", st(pg)["mapF"] == "-1")
    pg.keyboard.press("KeyM")
    check("M : ferme la carte", st(pg)["mode"] == "play")
    pg.keyboard.press("KeyM")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(100)
    check("Entrée : ferme la carte sans coup d'épée", st(pg)["mode"] == "play" and st(pg)["cd"] == 0)
    pg.keyboard.press("Escape")
    pg.keyboard.press("KeyM")
    check("pause puis M : carte", st(pg)["mode"] == "map" and st(pg)["mapFrom"] == "pause")
    pg.keyboard.press("Escape")
    check("Échap : retour à la pause", st(pg)["mode"] == "pause")
    pg.wait_for_timeout(400)  # garde de 0,35 s des menus
    sel0 = st(pg)["sel"]
    pg.keyboard.press("ArrowUp")  # de CARTE à REPRENDRE
    check("flèche haut : de CARTE à REPRENDRE", st(pg)["menu"][st(pg)["menuSel"]] == "REPRENDRE")
    pg.keyboard.press("ArrowUp")  # puis à la ligne des objets
    pg.keyboard.press("ArrowRight")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(100)
    s = st(pg)
    check("pause : flèches + Entrée choisissent l'objet et reprennent, sans coup d'épée",
          s["sel"] == (sel0 + 1) % 2 and s["mode"] == "play" and s["cd"] == 0, json.dumps([s["sel"], s["mode"], s["cd"]]))
    pg.keyboard.press("Escape")
    pg.keyboard.press("KeyR")
    check("pause : R change d'objet, reste en pause", st(pg)["sel"] == sel0 and st(pg)["mode"] == "pause")
    pg.keyboard.press("KeyP")
    pg.wait_for_timeout(100)
    pg.keyboard.press("KeyM")
    pg.keyboard.press("KeyP")
    check("carte : P (comme Start) ouvre la pause", st(pg)["mode"] == "pause")
    pg.keyboard.press("Escape")
    check("Échap : reprendre", st(pg)["mode"] == "play")
    # magie : seule jusqu'à la moitié, la potion au-delà
    pg.evaluate("window.__palaisTest.setMagic(7)")
    pg.wait_for_timeout(2000)
    check("magie : se remplit seule jusqu'à la moitié (8 sur 16), pas plus", st(pg)["magic"] == 8, str(st(pg)["magic"]))
    pg.evaluate("window.__palaisTest.setMagic(12)")
    pg.wait_for_timeout(800)
    check("magie : au-dessus de la moitié, pas de remplissage seul", st(pg)["magic"] == 12, str(st(pg)["magic"]))
    pg.evaluate("window.__palaisTest.setMagic(2)")
    pg.wait_for_timeout(300)
    m = st(pg)["magic"]
    check("magie : sous la moitié, elle remonte", 2 < m < 8, str(m))
    pg.evaluate("window.__palaisTest.give('magie')")
    check("magie : la potion remplit toute la barre", st(pg)["magic"] == 16)
    pg.keyboard.press("KeyM")
    t0 = st(pg)["time"]
    pg.wait_for_timeout(500)
    check("carte (clavier) : temps de jeu figé", st(pg)["time"] == t0)
    pg.keyboard.press("Escape")
    check("aucune erreur JS (carte, clavier)", not errors, "; ".join(errors))
    ctx.close()

    print("== carte et objets, tactile 390x780 mobile")
    ctx, pg, errors = new_page(browser, 390, 780, True)
    pg.get_by_text("JOUER", exact=True).first.tap()
    pg.wait_for_timeout(200)
    r = rect(pg, "#mapb")
    check("bouton Carte : cible d'au moins 44 px", r[2] - r[0] >= 44 and r[3] - r[1] >= 44, json.dumps(r))
    pg.locator("#mapb").tap()
    check("tap Carte : écran Carte", st(pg)["mode"] == "map")
    pg.locator(".tab[data-f='1']").tap()
    check("tap onglet 1", st(pg)["mapF"] == "1")
    pg.locator(".tab[data-f='RC']").tap()
    pg.get_by_text("RETOUR AU JEU", exact=True).first.tap()
    check("tap RETOUR AU JEU", st(pg)["mode"] == "play")
    pg.locator("#pzb").tap()
    pg.locator(".itm[data-i='1']").tap()
    pg.wait_for_timeout(100)
    check("pause : toucher un objet le choisit et reprend le jeu", st(pg)["sel"] == 1 and st(pg)["mode"] == "play" and st(pg)["cd"] == 0)
    pg.locator("#pzb").tap()
    pg.get_by_text("CARTE", exact=True).first.tap()
    check("pause : tap CARTE", st(pg)["mode"] == "map")
    pg.get_by_text("RETOUR", exact=True).first.tap()
    check("carte venue de la pause : tap RETOUR = pause", st(pg)["mode"] == "pause")
    pg.get_by_text("REPRENDRE", exact=True).first.tap()
    check("tap REPRENDRE", st(pg)["mode"] == "play" and st(pg)["sel"] == 1)
    # porte violette refermée : un point sur la carte (comme les portes à clé)
    pg.evaluate("window.__palaisTest.explore('-1')")
    before = pg.evaluate("window.__palaisTest.mapMarks('-1')")
    xy = pg.evaluate("window.__palaisTest.closeViolet('-1')")
    after = pg.evaluate("window.__palaisTest.mapMarks('-1')")
    check("carte : porte violette refermée = point violet", xy and "vdoor" not in before and after.count("vdoor") == 1,
          json.dumps([xy, before, after]))
    pg.locator("#mapb").tap()
    check("carte : légende « porte violette fermée »", "porte violette fermée" in pg.inner_text("#card"))
    pg.get_by_text("RETOUR AU JEU", exact=True).first.tap()
    check("aucune erreur JS (carte, tactile)", not errors, "; ".join(errors))
    ctx.close()

    # mini-carte : présente, dessinée, sans chevauchement (HUD, commandes, aide manette)
    for (w, h, mobile) in [(390, 780, True), (1200, 800, False), (1280, 800, True), (800, 1280, True)]:
        ctx, pg, errors = new_page(browser, w, h, mobile)
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(300)
        for dev in ("touch", "pad"):
            if dev == "pad":
                pg.evaluate("__connect()")
                pg.wait_for_timeout(200)
            else:
                pg.touchscreen.tap(w // 2, h // 2)
                pg.wait_for_timeout(150)
            mb = rect(pg, "#mapb")
            others = [q for q in ("#floor", "#mode", "#fxb", "#pzb", "#stick", "#atk", "#slotwrap", "#padhint", "#hearts", "#inv")
                      if visible(pg, q) and inter(mb, rect(pg, q))]
            check(f"mini-carte {w}x{h} ({dev}) : visible, dans l'écran, ne chevauche rien",
                  visible(pg, "#mini") and mb[0] >= 0 and mb[2] <= w and mb[3] <= h and not others, json.dumps([mb, others]))
        drawn = pg.evaluate("(() => { const c = document.getElementById('mini'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;"
                            " let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] + d[i+1] + d[i+2] > 150) n++; return n; })()")
        check(f"mini-carte {w}x{h} : salles visitées dessinées", drawn > 20, str(drawn))
        pg.screenshot(path=str(shots / f"test-minicarte-{w}x{h}.png"))
        check(f"aucune erreur JS (mini-carte {w}x{h})", not errors, "; ".join(errors))
        ctx.close()

    # ---------- 6. étape 7 : sauvegarde ----------
    def title_menu(pg):
        return [m for m in st(pg)["menu"] if m not in ("INSTALLER L'APPLI", "AUTRE PALAIS")]

    def saved(pg):
        return pg.evaluate("(() => { const s = window.__palaisTest.state(); return JSON.parse(localStorage.getItem(s.saveKey) || 'null'); })()")

    print("== sauvegarde, clavier 1200x800")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    check("sauvegarde : sans partie, le titre propose JOUER seul", title_menu(pg) == ["JOUER"], json.dumps(st(pg)["menu"]))
    check("sauvegarde : rien n'est écrit sur l'écran titre", saved(pg) is None)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    check("sauvegarde : JOUER écrit une partie (point de reprise = l'entrée)",
          (saved(pg) or {}).get("cp") == ["RC", 22, 26], json.dumps(saved(pg) and saved(pg).get("cp")))
    for c in ("petite-cle", "bottes", "coeur-entier"):
        pg.evaluate(f"window.__palaisTest.give('{c}')")
    pg.evaluate("window.__palaisTest.openChest(25, 13)")  # RC 25,13 : coffre de la petite clé
    pg.wait_for_timeout(600)
    pg.evaluate("window.__palaisTest.tp('1', 15, 3)")
    pg.wait_for_timeout(150)
    pg.keyboard.down("ArrowRight")
    pg.wait_for_timeout(450)
    pg.keyboard.up("ArrowRight")
    pg.wait_for_timeout(150)
    s = st(pg)
    check("point de sauvegarde (1 17,3) touché : « Partie sauvegardée », point de reprise",
          s["cp"] == "1,17,3" and "Partie sauvegard" in pg.inner_text("#toast"), json.dumps([s["tx"], s["ty"], s["cp"]]))
    check("sauvegarde écrite tout de suite (point de reprise 1 17,3)", (saved(pg) or {}).get("cp") == ["1", 17, 3])
    pg.screenshot(path=str(shots / "test-sauvegarde-point-1200.png"))
    before = st(pg)
    # mort : retour au point de sauvegarde, reine blessée remise à neuf
    pg.evaluate("window.__palaisTest.tp('RC', 22, 20)")
    pg.evaluate("window.__palaisTest.hitQueen(5)")
    q = st(pg)["queen"]
    check("reine blessée (test)", q and q["hp"] == q["max"] - 5, json.dumps(q))
    pg.evaluate("window.__palaisTest.die()")
    pg.wait_for_timeout(450)
    check("mort : le message parle du point de sauvegarde", "point de sauvegarde" in pg.inner_text("#card"))
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    s = st(pg)
    check("mort : on repart du dernier point de sauvegarde touché (étage 1, 17,3), cœurs pleins",
          s["mode"] == "play" and s["floor"] == "1" and (s["tx"], s["ty"]) == (17, 3) and s["hp"] == s["max"],
          json.dumps([s["floor"], s["tx"], s["ty"], s["hp"], s["max"]]))
    check("mort : la reine encore vivante repart avec tous ses points de vie, à sa place",
          s["queen"]["hp"] == s["queen"]["max"] and s["queen"]["home"] and not s["queen"]["awake"], json.dumps(s["queen"]))
    pg.wait_for_timeout(300)
    pg.keyboard.press("Escape")
    check("pause : la partie est écrite (temps de jeu)", abs((saved(pg) or {}).get("time", -9) - st(pg)["time"]) < 0.2,
          json.dumps([(saved(pg) or {}).get("time"), st(pg)["time"]]))
    pg.keyboard.press("Escape")
    t_before = st(pg)["time"]
    pg.reload()
    pg.wait_for_timeout(1200)
    s = st(pg)
    check("rechargement : CONTINUER (choisi) puis NOUVELLE PARTIE", title_menu(pg) == ["CONTINUER", "NOUVELLE PARTIE"]
          and s["menuSel"] == 0 and s["mode"] == "title", json.dumps([s["menu"], s["menuSel"]]))
    pg.screenshot(path=str(shots / "test-sauvegarde-titre-1200.png"))
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    s = st(pg)
    check("CONTINUER (Entrée) : au point de sauvegarde, étage 1, 17,3",
          s["mode"] == "play" and s["floor"] == "1" and (s["tx"], s["ty"]) == (17, 3), json.dumps([s["floor"], s["tx"], s["ty"]]))
    check("CONTINUER : clé, bottes, cœurs max, pièces, bombes gardés",
          s["key"] == before["key"] and s["boots"] and s["max"] == before["max"] and s["max"] > 12
          and s["coin"] == before["coin"] and s["bomb"] == before["bomb"], json.dumps([before, s]))
    check("CONTINUER : coffre ouvert reste ouvert", s["chestsOpen"] == before["chestsOpen"] >= 1, json.dumps([before["chestsOpen"], s["chestsOpen"]]))
    check("CONTINUER : salles vues gardées (carte)", s["seen"]["1"] >= 1 and s["seen"]["RC"] >= before["seen"]["RC"],
          json.dumps([before["seen"], s["seen"]]))
    check("CONTINUER : temps de jeu gardé", s["time"] >= t_before - 0.5, json.dumps([t_before, s["time"]]))
    check("aucune erreur JS (sauvegarde, clavier)", not errors, "; ".join(errors))
    # fin du palais gardée : après « Continuer à explorer » et un rechargement, l'écran de fin ne revient pas
    end_screen(pg, "sauvegarde, fin")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    check("fin : continuer à explorer", st(pg)["mode"] == "play")
    pg.reload()
    pg.wait_for_timeout(1200)
    check("fin puis rechargement : le titre parle du palais terminé", "palais terminé" in pg.inner_text("#card"))
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    s = st(pg)
    check("fin puis CONTINUER : bijou, boss vaincus et fin gardés (à l'entrée)",
          s["finished"] and s["won"] and s["bijou"] >= 1 and s["bossesDead"] == 2 and s["cp"] == "RC,22,26", json.dumps(s))
    pg.evaluate("window.__palaisTest.fin()")
    pg.wait_for_timeout(3000)
    check("fin puis CONTINUER : l'écran de fin ne revient pas", st(pg)["mode"] == "play" and pg.is_hidden("#overlay"))
    # NOUVELLE PARTIE au clavier : NON garde la partie, OUI l'efface
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(100)
    s = st(pg)
    check("NOUVELLE PARTIE (clavier) : on demande d'abord, NON choisi",
          s["mode"] == "title" and s["menu"] == ["NON, RETOUR", "OUI, EFFACER"] and s["menuSel"] == 0, json.dumps([s["menu"], s["menuSel"]]))
    pg.keyboard.press("Enter")  # garde de 0,35 s : un appui trop rapide ne fait rien
    check("confirmation : un appui immédiat (moins de 0,35 s) ne fait rien", st(pg)["menu"] == ["NON, RETOUR", "OUI, EFFACER"])
    pg.wait_for_timeout(400)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(100)
    check("NON, RETOUR : retour au titre, partie gardée", title_menu(pg) == ["CONTINUER", "NOUVELLE PARTIE"] and saved(pg) is not None)
    pg.wait_for_timeout(400)
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(400)
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    s = st(pg)
    check("OUI, EFFACER : nouvelle partie, à l'entrée, rien gardé",
          s["mode"] == "play" and s["floor"] == "RC" and s["key"] == 0 and not s["boots"] and s["max"] == 12
          and s["bijou"] == 0 and not s["finished"] and s["chestsOpen"] == 0 and s["time"] < 2, json.dumps(s))
    check("OUI, EFFACER : la nouvelle sauvegarde repart de zéro", (saved(pg) or {}).get("fin") is False
          and (saved(pg) or {}).get("cp") == ["RC", 22, 26])
    # données abîmées : ignorées sans erreur. Le jeu sauvegarde en partant (pagehide) : la donnée abîmée est écrite
    # par des écouteurs posés après ceux du jeu (pagehide, visibilitychange), donc juste après sa sauvegarde.
    def put_save(pg, raw):
        pg.evaluate("v => { const k = window.__palaisTest.state().saveKey, put = () => localStorage.setItem(k, v);"
                    " addEventListener('pagehide', put); document.addEventListener('visibilitychange', put); }", raw)
        pg.reload()
    for label, raw in [("texte illisible", "{pas du json"), ("autre niveau", '{"v":1,"id":"palais-9","inv":{},"fl":{}}'),
                       ("autre version", '{"v":99,"id":"palais-1","inv":{},"fl":{}}'), ("tableau", "[1,2,3]")]:
        put_save(pg, raw)
        pg.wait_for_timeout(1000)
        check(f"sauvegarde abîmée ({label}) : ignorée, JOUER seul", title_menu(pg) == ["JOUER"], json.dumps(st(pg)["menu"]))
    odd = json.dumps({"v": 1, "id": "palais-1", "inv": {"key": "x", "coin": 1e9, "boots": 3, "bomb": -4}, "max": "beaucoup",
                      "magic": None, "time": -5, "sel": 99, "cp": ["9", 1, 1],
                      "fl": {"1": {"open": [[999, 3], "x", [3]], "chests": "non", "ants": [5, None], "drops": [[1, 2, "dragon"], [40, 40, "bombe"]],
                                   "rooms": [[-1, -1]], "cells": None},
                             "RC": None, "7": {"open": []}}})
    put_save(pg, odd)
    pg.wait_for_timeout(1000)
    check("sauvegarde aux valeurs bizarres : CONTINUER proposé", title_menu(pg) == ["CONTINUER", "NOUVELLE PARTIE"])
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    s = st(pg)
    check("valeurs bizarres ignorées : on joue, à l'entrée, compteurs bornés",
          s["mode"] == "play" and s["floor"] == "RC" and s["key"] == 0 and s["coin"] == 999 and s["bomb"] == 0
          and s["max"] == 12, json.dumps(s))
    check("aucune erreur JS (sauvegarde, clavier, fin, abîmée)", not errors, "; ".join(errors))
    ctx.close()

    print("== sauvegarde, rechargement entre le bijou et l'écran de fin")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    pg.evaluate("window.__palaisTest.fin()")  # bijou pris : téléportation, écran de fin 2,5 s plus tard
    pg.wait_for_timeout(500)
    sv = saved(pg) or {}
    check("bijou pris : sauvegarde fin vraie, écran de fin pas encore vu", sv.get("fin") is True and sv.get("won") is False,
          json.dumps([sv.get("fin"), sv.get("won")]))
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    s = st(pg)
    check("rechargé pendant le délai : CONTINUER montre l'écran de fin",
          s["mode"] == "win" and s["menu"] == ["CONTINUER À EXPLORER", "REJOUER"], json.dumps([s["mode"], s["menu"]]))
    pg.wait_for_timeout(400)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    check("puis CONTINUER À EXPLORER : on joue", st(pg)["mode"] == "play" and (saved(pg) or {}).get("won") is True)
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(3000)
    check("rechargé encore : l'écran de fin ne revient plus", st(pg)["mode"] == "play" and pg.is_hidden("#overlay"))
    check("aucune erreur JS (fin rechargée)", not errors, "; ".join(errors))
    ctx.close()

    print("== sauvegarde, manette 1200x800")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.evaluate("__connect()")
    pg.wait_for_timeout(200)
    press(pg, 0)
    pg.wait_for_timeout(200)
    pg.evaluate("window.__palaisTest.give('petite-cle')")
    pg.evaluate("window.__palaisTest.tp('1', 17, 4)")
    pg.wait_for_timeout(100)
    pg.evaluate("__btn(12, true)")
    pg.wait_for_timeout(350)
    pg.evaluate("__btn(12, false)")
    pg.wait_for_timeout(150)
    check("manette : point de sauvegarde touché", st(pg)["cp"] == "1,17,3", json.dumps([st(pg)["tx"], st(pg)["ty"]]))
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.evaluate("__connect()")
    pg.wait_for_timeout(200)
    check("manette : CONTINUER choisi", st(pg)["menuSel"] == 0 and title_menu(pg)[0] == "CONTINUER")
    tap_dpad(pg, 13)
    check("manette : croix bas = NOUVELLE PARTIE", st(pg)["menu"][st(pg)["menuSel"]] == "NOUVELLE PARTIE")
    press(pg, 0)
    pg.wait_for_timeout(100)
    s = st(pg)
    check("manette : NOUVELLE PARTIE demande d'abord (NON choisi)", s["menu"] == ["NON, RETOUR", "OUI, EFFACER"] and s["menuSel"] == 0)
    pg.wait_for_timeout(400)
    press(pg, 0)
    pg.wait_for_timeout(100)
    check("manette : NON, RETOUR revient au titre", title_menu(pg) == ["CONTINUER", "NOUVELLE PARTIE"] and st(pg)["menuSel"] == 0)
    pg.wait_for_timeout(400)
    press(pg, 0)
    pg.wait_for_timeout(200)
    s = st(pg)
    check("manette : CONTINUER au bouton du bas (étage 1, clé gardée)", s["mode"] == "play" and s["floor"] == "1" and s["key"] == 1,
          json.dumps([s["mode"], s["floor"], s["key"]]))
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.evaluate("__connect()")
    pg.wait_for_timeout(200)
    tap_dpad(pg, 13)
    press(pg, 0)
    pg.wait_for_timeout(400)
    tap_dpad(pg, 13)
    check("manette : croix bas = OUI, EFFACER", st(pg)["menu"][st(pg)["menuSel"]] == "OUI, EFFACER")
    press(pg, 0)
    pg.wait_for_timeout(200)
    s = st(pg)
    check("manette : OUI, EFFACER = nouvelle partie à l'entrée", s["mode"] == "play" and s["floor"] == "RC" and s["key"] == 0)
    check("aucune erreur JS (sauvegarde, manette)", not errors, "; ".join(errors))
    ctx.close()

    print("== sauvegarde, tactile 390x780 mobile")
    ctx, pg, errors = new_page(browser, 390, 780, True)
    pg.get_by_text("JOUER", exact=True).first.tap()
    pg.wait_for_timeout(200)
    pg.evaluate("window.__palaisTest.give('bottes')")
    pg.evaluate("window.__palaisTest.saveNow()")
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.screenshot(path=str(shots / "test-sauvegarde-titre-390.png"))
    pg.get_by_text("NOUVELLE PARTIE", exact=True).first.tap()
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(shots / "test-sauvegarde-confirmation-390.png"))
    pg.get_by_text("NON, RETOUR", exact=True).first.tap()
    pg.wait_for_timeout(400)
    check("tactile : NON, RETOUR garde la partie", title_menu(pg) == ["CONTINUER", "NOUVELLE PARTIE"])
    pg.get_by_text("CONTINUER", exact=True).first.tap()
    pg.wait_for_timeout(200)
    check("tactile : CONTINUER (bottes gardées)", st(pg)["mode"] == "play" and st(pg)["boots"])
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.get_by_text("NOUVELLE PARTIE", exact=True).first.tap()
    pg.wait_for_timeout(400)
    pg.get_by_text("OUI, EFFACER", exact=True).first.tap()
    pg.wait_for_timeout(200)
    check("tactile : OUI, EFFACER = nouvelle partie (plus de bottes)", st(pg)["mode"] == "play" and not st(pg)["boots"])
    check("aucune erreur JS (sauvegarde, tactile)", not errors, "; ".join(errors))
    ctx.close()

    # ---------- 7. Son et musique (étape 7) ----------
    def au(pg):
        return pg.evaluate("window.__palaisTest.audio()")

    def wait_song(pg, name, ms=3000):
        for _ in range(ms // 100):
            if au(pg)["song"] == name:
                break
            pg.wait_for_timeout(100)
        return au(pg)

    print("== son et musique, clavier 1200x800")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.evaluate("localStorage.removeItem('palais-son')")
    a0 = au(pg)
    check("son : pas d'AudioContext avant le premier geste", a0["ctx"] is None, json.dumps(a0))
    pg.keyboard.press("KeyZ")  # une touche sans effet sur le titre (la flèche bas irait sur AUTRE PALAIS)
    pg.wait_for_timeout(700)
    a = au(pg)
    check("son : une touche démarre le son, air du titre joué", a["ctx"] == "running" and a["song"] == "titre" and a["notes"] > 0,
          json.dumps(a))
    pg.keyboard.press("Enter")
    a = wait_song(pg, "RC")
    n0 = a["notes"]
    pg.wait_for_timeout(800)
    a = au(pg)
    check("son : air du rez-de-chaussée en jeu, notes posées en continu", a["song"] == "RC" and a["playing"] and a["notes"] > n0, json.dumps(a))
    s0 = a["sfx"]
    pg.keyboard.press("Space")
    pg.wait_for_timeout(200)
    check("son : coup d'épée = un bruitage", au(pg)["sfx"] > s0)
    pg.evaluate("window.__palaisTest.tp('-1', 14, 16)")
    check("son : étage -1 = air de la cave", wait_song(pg, "-1")["song"] == "-1")
    pg.evaluate("window.__palaisTest.tp('1', 17, 3)")
    check("son : étage 1 = son air", wait_song(pg, "1")["song"] == "1")
    pg.evaluate("window.__palaisTest.hitQueen(1)")
    check("son : reine réveillée = air du boss", wait_song(pg, "reine")["song"] == "reine")
    kf = pg.evaluate("window.__palaisTest.wakeKing()")
    pg.evaluate(f"window.__palaisTest.tp({kf!r}, 30, 3)")
    check("son : roi réveillé = son air à lui (pas celui de la reine)", wait_song(pg, "roi")["song"] == "roi", str(kf))
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(300)
    a = au(pg)
    check("son : pause = musique baissée", st(pg)["mode"] == "pause" and a["duck"] < 1, json.dumps(a))
    check("son : bouton SON : TOUT dans la pause", "SON : TOUT" in st(pg)["menu"], json.dumps(st(pg)["menu"]))
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(300)
    check("son : reprise = musique remise", au(pg)["duck"] == 1)
    # touche N : tout -> sans musique -> muet -> tout, mémorisé
    pg.keyboard.press("KeyN")
    pg.wait_for_timeout(300)
    a = au(pg)
    check("son : N = sans musique (plus d'air, réglage mémorisé)", a["mode"] == 1 and not a["playing"]
          and pg.evaluate("localStorage.getItem('palais-son')") == "1", json.dumps(a))
    s0 = a["sfx"]
    pg.keyboard.press("Space")
    pg.wait_for_timeout(200)
    check("son : sans musique, les bruitages restent", au(pg)["sfx"] > s0)
    pg.keyboard.press("KeyN")
    pg.wait_for_timeout(200)
    a = au(pg)
    s0, n0 = a["sfx"], a["notes"]
    pg.keyboard.press("Space")
    pg.wait_for_timeout(600)
    a = au(pg)
    check("son : N encore = muet (aucun bruitage, aucune note)", a["mode"] == 2 and a["sfx"] == s0 and a["notes"] == n0, json.dumps(a))
    check("son : icône du HUD éteinte en muet", pg.get_attribute("#sndb", "aria-pressed") == "false")
    pg.reload()
    pg.wait_for_timeout(1200)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(500)
    a = au(pg)
    check("son : muet gardé après un rechargement", a["mode"] == 2 and not a["playing"], json.dumps(a))
    pg.keyboard.press("KeyN")
    a = wait_song(pg, st(pg)["floor"])
    check("son : N depuis muet = tout, la musique repart", a["mode"] == 0 and a["playing"], json.dumps(a))
    pg.evaluate("window.__palaisTest.fin()")
    for _ in range(40):
        if st(pg)["mode"] == "win":
            break
        pg.wait_for_timeout(200)
    check("son : écran de fin = fanfare", wait_song(pg, "fin")["song"] == "fin")
    a = au(pg)
    check("son : aucune erreur audio (clavier)", a["errors"] == 0, a["lastErr"])
    check("aucune erreur JS (son, clavier)", not errors, "; ".join(errors))
    ctx.close()

    print("== son : manette (bouton du bas comme premier geste, bouton SON de la pause)")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.evaluate("localStorage.removeItem('palais-son')")
    pg.evaluate("__connect()")
    pg.wait_for_timeout(200)
    press(pg, 0)
    pg.wait_for_timeout(900)
    a = au(pg)
    note_on = pg.evaluate("document.getElementById('note').classList.contains('on') && document.getElementById('note').textContent")
    check("manette : JOUER au bouton du bas, le son démarre ou un message demande de toucher l'écran",
          st(pg)["mode"] == "play" and (a["ctx"] == "running" or "son" in (note_on or "")), json.dumps([a, note_on]))
    pg.mouse.click(600, 400)  # un geste réel : le son est permis (dans la vraie vie, un toucher)
    pg.wait_for_timeout(300)
    press(pg, 9)
    pg.wait_for_timeout(450)
    menu = st(pg)["menu"]
    for _ in range(6):
        if st(pg)["menu"][st(pg)["menuSel"]].startswith("SON"):
            break
        tap_dpad(pg, 13)
    check("manette : la croix atteint SON : TOUT dans la pause", st(pg)["menu"][st(pg)["menuSel"]] == "SON : TOUT", json.dumps(menu))
    press(pg, 0)
    pg.wait_for_timeout(150)
    s = st(pg)
    check("manette : bouton du bas = SON : SANS MUSIQUE, on reste en pause, même bouton choisi",
          s["mode"] == "pause" and s["menu"][s["menuSel"]] == "SON : SANS MUSIQUE" and au(pg)["mode"] == 1, json.dumps([s["menu"], s["menuSel"]]))
    press(pg, 0)
    pg.wait_for_timeout(150)
    check("manette : un appui = un cran (SON : MUET)", st(pg)["menu"][st(pg)["menuSel"]] == "SON : MUET" and au(pg)["mode"] == 2)
    press(pg, 0)
    pg.wait_for_timeout(150)
    press(pg, 9)
    pg.wait_for_timeout(300)
    check("manette : retour à SON : TOUT, Start reprend le jeu", au(pg)["mode"] == 0 and st(pg)["mode"] == "play")
    check("son : aucune erreur audio (manette)", au(pg)["errors"] == 0, au(pg)["lastErr"])
    check("aucune erreur JS (son, manette)", not errors, "; ".join(errors))
    ctx.close()

    print("== son : tactile 390x780 mobile (bouton Son du HUD)")
    ctx, pg, errors = new_page(browser, 390, 780, True)
    pg.evaluate("localStorage.removeItem('palais-son')")
    pg.get_by_text("JOUER", exact=True).first.tap()
    pg.wait_for_timeout(500)
    check("tactile : toucher JOUER démarre le son", au(pg)["ctx"] == "running", json.dumps(au(pg)))
    r_snd, r_pz = rect(pg, "#sndb"), rect(pg, "#pzb")
    check("tactile : bouton Son visible, à côté de Pause sans le chevaucher", visible(pg, "#sndb") and not inter(r_snd, r_pz)
          and not inter(r_snd, rect(pg, "#mapb")), json.dumps([r_snd, r_pz]))
    pg.locator("#sndb").tap()
    pg.wait_for_timeout(200)
    check("tactile : Son -> sans musique (mémorisé)", au(pg)["mode"] == 1 and pg.evaluate("localStorage.getItem('palais-son')") == "1")
    pg.locator("#sndb").tap()
    pg.wait_for_timeout(200)
    check("tactile : Son -> muet", au(pg)["mode"] == 2 and st(pg)["mode"] == "play")
    pg.locator("#sndb").tap()
    pg.wait_for_timeout(200)
    check("tactile : Son -> tout", au(pg)["mode"] == 0)
    pg.locator("#pzb").tap()
    pg.wait_for_timeout(400)
    pg.get_by_text("SON : TOUT", exact=True).first.tap()
    pg.wait_for_timeout(200)
    check("tactile : bouton SON de la pause (reste en pause)", au(pg)["mode"] == 1 and st(pg)["mode"] == "pause")
    pg.screenshot(path=str(shots / "test-son-pause-390.png"))
    check("son : aucune erreur audio (tactile)", au(pg)["errors"] == 0, au(pg)["lastErr"])
    check("aucune erreur JS (son, tactile)", not errors, "; ".join(errors))
    ctx.close()

    # ---------- 8. palais 2, étapes 3-4 : bouton d'attaque tenu, héros L-1 ----------
    def kinds(pg):
        return [x["k"] for x in st(pg)["shots"]]

    def hold_key(pg, key, ms):
        pg.keyboard.down(key)
        pg.wait_for_timeout(ms)
        s = st(pg)
        pg.keyboard.up(key)
        pg.wait_for_timeout(60)
        return s

    L1 = "palais=essai&heros=l-1"  # salle de test data/essai-p2/ (pas un palais jouable)
    print("== bouton tenu : Bonnet-Vert inchangé (palais 1, clavier)")
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    s = hold_key(pg, "Space", 900)
    check("Bonnet-Vert : Espace tenu = bouton tenu pour la couche input", s["fireHeld"] and s["arme"] == "epee", json.dumps(s["fireHeld"]))
    check("Bonnet-Vert : Espace tenu = un seul coup d'épée, aucune boule, aucune charge",
          not s["shots"] and s["chg"] < 0 and s["cd"] == 0, json.dumps([s["shots"], s["chg"], s["cd"]]))
    check("Bonnet-Vert : relâché, plus tenu", not st(pg)["fireRaw"])
    check("aucune erreur JS (Bonnet-Vert, bouton tenu)", not errors, "; ".join(errors))
    ctx.close()

    print("== L-1 au clavier, palais 2, 1200x800")
    ctx, pg, errors = new_page(browser, 1200, 800, False, query=L1)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    s = st(pg)
    check("L-1 : héros L-1, canon, 10 cœurs, pas d'arc", s["heros"] == "L-1" and s["arme"] == "canon" and s["hp"] == 20
          and s["max"] == 20 and "arc" not in s["items"] and s["bomb"] == 8, json.dumps([s["heros"], s["hp"], s["items"]]))
    check("L-1 : le gros bouton s'appelle TIR", pg.inner_text("#atk").strip() == "TIR")
    check("L-1 : sauvegarde à part (clé du palais 2 + l-1)", s["saveKey"].endswith(":l-1"), s["saveKey"])
    pg.evaluate("window.__palaisTest.clearAnts()")
    pg.keyboard.press("Space")
    pg.wait_for_timeout(50)
    s = st(pg)
    check("L-1 : appui court = une petite boule (1 dégât), pas de charge",
          kinds(pg).count("boule") == 1 and s["shots"][0]["dmg"] == 1 and s["chg"] < 0, json.dumps(s["shots"]))
    pg.wait_for_timeout(900)
    most = 0
    for _ in range(7):
        pg.keyboard.press("Space")
        pg.wait_for_timeout(110)
        most = max(most, kinds(pg).count("boule"))
    check("L-1 : 3 petites boules à l'écran au plus", most == 3, str(most))
    pg.wait_for_timeout(1000)
    s = hold_key(pg, "Space", 500)
    pg.wait_for_timeout(50)
    check("L-1 : relâché avant la charge pleine = rien de plus que la petite boule",
          "bouleC" not in kinds(pg) and 0.3 < s["chg"] < 1, json.dumps([s["chg"], kinds(pg)]))
    pg.wait_for_timeout(900)
    pg.keyboard.down("Space")
    pg.wait_for_timeout(600)
    s0 = st(pg)
    pg.keyboard.down("ArrowLeft")
    pg.wait_for_timeout(500)
    pg.keyboard.up("ArrowLeft")
    s1 = st(pg)
    check("L-1 : Espace tenu = charge qui monte, bouton tenu", s0["fireHeld"] and s1["chg"] > s0["chg"] > 0.4, json.dumps([s0["chg"], s1["chg"]]))
    check("L-1 : on marche en chargeant", s1["x"] < s0["x"] - 20 and s1["chg"] > 0, json.dumps([s0["x"], s1["x"]]))
    pg.wait_for_timeout(300)
    pg.keyboard.down("ArrowRight")  # regarder à droite
    pg.wait_for_timeout(120)
    pg.keyboard.up("ArrowRight")
    pg.screenshot(path=str(shots / "test-l1-charge-1200.png"))
    pg.keyboard.up("Space")
    pg.wait_for_timeout(60)
    sh = st(pg)["shots"]
    big = [x for x in sh if x["k"] == "bouleC"]
    check("L-1 : relâché après ~1,2 s = une boule chargée (3 dégâts)", len(big) == 1 and big[0]["dmg"] == 3, json.dumps(sh))
    check("L-1 : la charge retombe après le tir", st(pg)["chg"] < 0)
    pg.wait_for_timeout(1300)
    # coffre (13,4) : L-1 l'ouvre en marchant contre lui au moins 0,3 s (Diego, réponse B), pas en le touchant
    # brièvement ni en tirant dessus
    def chest_open(pg):
        return [c["open"] for c in st(pg)["chests"] if (c["tx"], c["ty"]) == (13, 4)][0]

    pg.evaluate("window.__palaisTest.tp('RC', 9, 4)")
    hold_key(pg, "ArrowRight", 80)
    pg.keyboard.press("Space")
    pg.wait_for_timeout(600)
    check("L-1 : une boule sur le coffre ne l'ouvre pas", not chest_open(pg) and not st(pg)["capsule"])
    pg.evaluate("window.__palaisTest.tp('RC', 12, 4)")
    hold_key(pg, "ArrowRight", 150)
    check("L-1 : contact bref (< 0,3 s) avec le coffre = toujours fermé", not chest_open(pg))
    pg.evaluate("window.__palaisTest.tp('RC', 12, 4)")
    hold_key(pg, "ArrowRight", 700)
    check("L-1 : marcher contre le coffre ~0,3 s l'ouvre : capsule du Docteur L", chest_open(pg) and st(pg)["capsule"])
    check("capsule du Docteur L : message", "Capsule du Docteur L" in pg.inner_text("#toast"), pg.inner_text("#toast"))
    hold_key(pg, "ArrowUp", 150)  # regarder vers le haut (un appui trop bref peut tomber entre deux images)
    hold_key(pg, "Space", 1200)
    big = [x for x in st(pg)["shots"] if x["k"] == "bouleC"]
    check("L-1 + capsule : 3 boules chargées en éventail vers le haut",
          len(big) == 3 and all(b["vy"] < 0 for b in big) and len({b["vx"] for b in big}) == 3, json.dumps(big))
    check("L-1 + capsule : chaque boule de l'éventail fait 2 dégâts (délégation, choix A)", big and all(b["dmg"] == 2 for b in big), json.dumps(big))
    pg.screenshot(path=str(shots / "test-l1-eventail-1200.png"))
    pg.wait_for_timeout(1300)
    # touche encore tenue quand la pause se ferme : pas de charge avant de l'avoir relâchée
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(450)
    pg.keyboard.down("Enter")  # REPRENDRE, Entrée gardée enfoncée
    pg.wait_for_timeout(1300)
    s = st(pg)
    check("clavier : Entrée tenue en fermant la pause = pas de charge ni de boule",
          s["mode"] == "play" and s["chg"] < 0 and not s["fireHeld"] and s["fireRaw"] and not s["shots"], json.dumps([s["mode"], s["chg"], s["shots"]]))
    pg.keyboard.up("Enter")
    pg.wait_for_timeout(100)
    s = hold_key(pg, "Space", 600)
    check("clavier : relâchée puis tenue à nouveau = la charge marche", s["chg"] > 0.4 and not s["fireLock"], json.dumps(s["chg"]))
    pg.wait_for_timeout(200)
    # pause pendant la charge : la charge est annulée sans tir
    pg.keyboard.down("Space")
    pg.wait_for_timeout(1200)
    pg.keyboard.press("Escape")
    pg.keyboard.up("Space")
    pg.wait_for_timeout(300)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(200)
    check("clavier : pause pendant la charge = charge annulée, pas de boule chargée",
          st(pg)["mode"] == "play" and "bouleC" not in kinds(pg), json.dumps(kinds(pg)))
    pg.evaluate("window.__palaisTest.give('arc')")
    check("L-1 : un arc trouvé n'entre pas dans l'inventaire (ni flèches)", not st(pg)["arc"] and st(pg)["arrow"] == 0)
    check("aucune erreur JS (L-1, clavier)", not errors, "; ".join(errors))
    ctx.close()

    print("== Bonnet-Vert dans la salle de test : marcher contre un coffre ne l'ouvre pas")
    ctx, pg, errors = new_page(browser, 1200, 800, False, query="palais=essai")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    pg.evaluate("window.__palaisTest.clearAnts()")
    pg.evaluate("window.__palaisTest.tp('RC', 12, 4)")
    hold_key(pg, "ArrowRight", 900)
    check("Bonnet-Vert : marcher contre le coffre ne l'ouvre pas (il l'ouvre à l'épée)",
          not [c["open"] for c in st(pg)["chests"] if (c["tx"], c["ty"]) == (13, 4)][0])
    pg.keyboard.press("Space")
    pg.wait_for_timeout(300)
    check("Bonnet-Vert : un coup d'épée l'ouvre", [c["open"] for c in st(pg)["chests"] if (c["tx"], c["ty"]) == (13, 4)][0])
    check("aucune erreur JS (Bonnet-Vert, coffre)", not errors, "; ".join(errors))
    ctx.close()

    print("== L-1 : la boule chargée traverse les fourmis")
    ctx, pg, errors = new_page(browser, 1200, 800, False, query=L1)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(200)
    pg.evaluate("window.__palaisTest.tp('RC', 10, 7)")
    hold_key(pg, "ArrowUp", 120)
    n0 = len(st(pg)["ants"])
    # charge 1,3 s, puis les deux fourmis de test sont remises dans la colonne juste avant le tir
    # (sinon elles ont pu marcher hors de la ligne pendant la charge et le test dépend du hasard)
    pg.keyboard.down("Space")
    pg.wait_for_timeout(1300)
    pg.evaluate("window.__palaisTest.antsTo([[10,3],[10,5]])")
    pg.keyboard.up("Space")
    seen = []
    for _ in range(12):
        pg.wait_for_timeout(80)
        seen.append(kinds(pg).count("bouleC"))
    n1 = len(st(pg)["ants"])
    check("boule chargée : deux fourmis (2 et 3 coups) tuées par une seule boule", n0 - n1 >= 2, json.dumps([n0, n1, seen]))
    check("aucune erreur JS (L-1, fourmis)", not errors, "; ".join(errors))
    ctx.close()

    print("== L-1 à la manette, 390x780 mobile")
    ctx, pg, errors = new_page(browser, 390, 780, True, query=L1)
    pg.evaluate("__connect()")
    pg.wait_for_timeout(200)
    press(pg, 0)
    pg.wait_for_timeout(300)
    check("manette : JOUER, L-1", st(pg)["mode"] == "play" and st(pg)["heros"] == "L-1")
    check("manette : aide « Tir » pour le bouton du bas", "Tir" in pg.inner_text("#padhint"))
    pg.evaluate("window.__palaisTest.clearAnts()")
    pg.wait_for_timeout(900)  # le bouton de JOUER est relâché : plus de verrou
    press(pg, 0)
    check("manette : appui court = petite boule", kinds(pg).count("boule") == 1, json.dumps(kinds(pg)))
    pg.wait_for_timeout(900)
    pg.evaluate("__btn(0, true)")
    pg.wait_for_timeout(1200)
    s = st(pg)
    pg.evaluate("__btn(0, false)")
    pg.wait_for_timeout(80)
    check("manette : bouton du bas tenu = charge pleine", s["fireHeld"] and s["chg"] >= 1, json.dumps(s["chg"]))
    check("manette : relâché = boule chargée", "bouleC" in kinds(pg), json.dumps(kinds(pg)))
    pg.wait_for_timeout(1300)
    press(pg, 9)
    pg.wait_for_timeout(450)
    pg.evaluate("__btn(0, true)")  # REPRENDRE au bouton du bas, gardé enfoncé
    pg.wait_for_timeout(1300)
    s = st(pg)
    check("manette : bouton tenu en fermant la pause = pas de charge",
          s["mode"] == "play" and s["chg"] < 0 and s["fireLock"] and not s["shots"], json.dumps([s["mode"], s["chg"], s["shots"]]))
    pg.evaluate("__btn(0, false)")
    pg.wait_for_timeout(100)
    pg.evaluate("__btn(0, true)")
    pg.wait_for_timeout(600)
    s = st(pg)
    pg.evaluate("__btn(0, false)")
    check("manette : relâché puis tenu = la charge marche", s["chg"] > 0.4 and not s["fireLock"], json.dumps(s["chg"]))
    check("aucune erreur JS (L-1, manette)", not errors, "; ".join(errors))
    ctx.close()

    print("== L-1 au doigt, 390x780 mobile")
    ctx, pg, errors = new_page(browser, 390, 780, True, query=L1)
    cdp = ctx.new_cdp_session(pg)

    def touch(kind, pts):
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for (i, x, y) in pts]})

    pg.get_by_text("JOUER", exact=True).first.tap()
    pg.wait_for_timeout(300)
    pg.evaluate("window.__palaisTest.clearAnts()")
    r = rect(pg, "#atk")
    ax, ay = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    check("tactile : bouton TIR visible", visible(pg, "#atk") and pg.inner_text("#atk").strip() == "TIR")
    pg.locator("#atk").tap()
    pg.wait_for_timeout(60)
    check("tactile : toucher TIR = petite boule", kinds(pg).count("boule") == 1, json.dumps(kinds(pg)))
    pg.wait_for_timeout(900)
    touch("touchStart", [(0, ax, ay)])
    pg.wait_for_timeout(1200)
    s = st(pg)
    pg.screenshot(path=str(shots / "test-l1-charge-390.png"))
    touch("touchEnd", [])
    pg.wait_for_timeout(80)
    check("tactile : TIR tenu au doigt = charge pleine", s["fireHeld"] and s["chg"] >= 1, json.dumps([s["fireRaw"], s["chg"]]))
    check("tactile : doigt levé = boule chargée", "bouleC" in kinds(pg) and not st(pg)["fireRaw"], json.dumps(kinds(pg)))
    pg.wait_for_timeout(1300)
    touch("touchStart", [(0, ax, ay)])  # doigt posé sur TIR, la pause s'ouvre et se ferme (autre doigt)
    pg.wait_for_timeout(100)
    pg.evaluate("document.getElementById('pzb').click()")
    pg.wait_for_timeout(450)
    check("tactile : pause ouverte, doigt toujours sur TIR", st(pg)["mode"] == "pause")
    pg.evaluate("[...document.querySelectorAll('#card button')].find(b => b.textContent === 'REPRENDRE').click()")
    pg.wait_for_timeout(1300)
    s = st(pg)
    check("tactile : doigt resté sur TIR en fermant la pause = pas de charge",
          s["mode"] == "play" and s["chg"] < 0 and s["fireRaw"] and not s["fireHeld"], json.dumps([s["mode"], s["chg"], s["fireRaw"]]))
    touch("touchEnd", [])
    pg.wait_for_timeout(100)
    check("tactile : doigt levé = verrou levé, aucune boule chargée", not st(pg)["fireLock"] and "bouleC" not in kinds(pg))
    check("aucune erreur JS (L-1, tactile)", not errors, "; ".join(errors))
    ctx.close()

    # ---------- 9. palais 2, étapes 5-6 : scorpions, roi scorpion, pièges, portes jaunes, trou ----------
    def until(pg, fn, ms, step=100):
        """Poll the game state until fn(state) is true (the Pi may run the game slower than real time)."""
        for _ in range(max(1, ms // step)):
            s = st(pg)
            if fn(s):
                return s
            pg.wait_for_timeout(step)
        return st(pg)

    def start(query, w=1200, h=800, mobile=False):
        ctx, pg, errors = new_page(browser, w, h, mobile, query=query)
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(300)
        return ctx, pg, errors

    T = "window.__palaisTest."
    P2L = "palais=2&heros=l-1"
    print("== palais 2 : carte, scorpion vert (L-1)")
    ctx, pg, errors = start(P2L)
    s = st(pg)
    check("palais 2 : départ étage 1, case 40,4 (flèche →), 2 étages, roi scorpion 50 PV",
          s["floor"] == "1" and (s["tx"], s["ty"]) == (40, 4) and s["zboss"] and s["zboss"]["max"] == 50,
          json.dumps([s["floor"], s["tx"], s["ty"], s["zboss"]]))
    check("palais 2 : salle de test pas mélangée (palais 1, 2 et essai construits)", s["palaisList"] == ["1", "2", "essai"], json.dumps(s["palaisList"]))
    check("palais 2 : portes jaunes fermées au départ, porte noire devant le roi",
          pg.evaluate(T + "tile('-1',15,12)") == "j" and pg.evaluate(T + "tile('-1',38,34)") == "j"
          and pg.evaluate(T + "tile('-1',19,12)") == "n")
    # scorpion vert parti de 1 25,3 : 3 petites boules (1 dégât chacune), tirées vers le haut depuis 3 cases dessous
    sv = [a for a in st(pg)["ants"] if a["o"] == "25,3"][0]
    pg.evaluate(T + f"tp('1',{sv['x'] // 32},{sv['y'] // 32 + 3})")
    hold_key(pg, "ArrowUp", 60)
    hps = []
    for _ in range(6):
        pg.keyboard.press("Space")
        pg.wait_for_timeout(350)
        sc = [a for a in st(pg)["ants"] if a["o"] == "25,3"]
        hps.append(sc[0]["hp"] if sc else 0)
        if not sc:
            break
    check("scorpion vert : 3 PV, vaincu par 3 petites boules", hps[:3] == [2, 1, 0], json.dumps(hps))
    check("aucune erreur JS (scorpion vert)", not errors, "; ".join(errors))
    ctx.close()

    print("== palais 2 : scorpion rose qui crache (L-1, sous-sol)")
    ctx, pg, errors = start(P2L)
    pg.evaluate(T + "tp('-1',38,21)")
    s = until(pg, lambda s: any(l["k"] == "poison" for l in s["lasers"]), 6000)
    check("scorpion rose : crache une goutte de poison vers le héros", any(l["k"] == "poison" for l in s["lasers"]), json.dumps(s["lasers"]))
    pg.screenshot(path=str(shots / "test-p2-rose-1200.png"))
    s = until(pg, lambda s: s["hp"] < 20, 6000)
    check("scorpion rose : le poison enlève 1 cœur", s["hp"] in (18, 16, 14), json.dumps(s["hp"]))
    rose = [a for a in s["ants"] if a["k"] == "scorpion-rose"]
    check("scorpion rose : garde ses distances (pas collé au héros)",
          rose and min(abs(a["x"] - s["x"]) + abs(a["y"] - s["y"]) for a in rose) > 48, json.dumps([rose, s["x"], s["y"]]))
    check("aucune erreur JS (scorpion rose)", not errors, "; ".join(errors))
    ctx.close()

    print("== palais 2 : pièges à pics (Bonnet-Vert, sous-sol)")
    ctx, pg, errors = start("palais=2")
    pg.evaluate(T + "killAll('-1')")  # personne ne gêne ; ouvre aussi les portes jaunes
    pg.evaluate(T + "tp('-1',15,15)")  # case libre au milieu de la croix de pièges
    pg.wait_for_timeout(2200)
    check("piège : à côté des pics, aucun dégât (10 cœurs de départ au palais 2)", st(pg)["hp"] == 20, json.dumps(st(pg)["hp"]))
    seen = set()
    for _ in range(30):
        seen.add(st(pg)["trap"])
        pg.wait_for_timeout(70)
    check("piège : les pics sortent et rentrent (rentrés, à moitié, sortis)", seen == {0, 1, 2}, json.dumps(sorted(seen)))
    until(pg, lambda s: s["trap"] == 0, 2000, 30)
    pg.evaluate(T + "tp('-1',15,14)")
    s = until(pg, lambda s: s["hp"] < 20, 4000, 50)
    check("piège : sur les pics quand ils sortent = 1 cœur", s["hp"] == 18, json.dumps(s["hp"]))
    pg.screenshot(path=str(shots / "test-p2-piege-1200.png"))
    check("aucune erreur JS (pièges)", not errors, "; ".join(errors))
    ctx.close()

    print("== palais 2 : portes jaunes (tous les scorpions du sous-sol), sauvegarde")
    ctx, pg, errors = start(P2L)
    n = pg.evaluate(T + "killAll('-1',1)")
    check("porte jaune : un scorpion du sous-sol encore vivant = fermée",
          n == 9 and pg.evaluate(T + "tile('-1',15,12)") == "j" and pg.evaluate(T + "tile('-1',38,33)") == "j", str(n))
    pg.evaluate(T + "killAll('-1')")
    check("porte jaune : tous les scorpions du sous-sol vaincus = les deux portes s'ouvrent",
          all(pg.evaluate(T + f"tile('-1',{x},{y})") == "J" for x, y in [(15, 12), (38, 33), (38, 34), (38, 35)]))
    check("porte jaune : message « Une porte jaune s'ouvre ! »", "Une porte jaune s'ouvre" in pg.inner_text("#toast"), pg.inner_text("#toast"))
    check("porte jaune : les scorpions de l'étage 1 ne comptent pas", pg.evaluate(T + "tile('1',40,4)") == "E" and
          len([a for a in st(pg)["ants"] if a["k"].startswith("scorpion")]) > 0)
    pg.evaluate(T + "tp('-1',17,12)")  # entre la porte jaune ouverte et la porte noire
    pg.evaluate(T + "saveNow()")
    pg.wait_for_timeout(200)
    pg.reload()
    pg.wait_for_timeout(1300)
    pg.keyboard.press("Enter")  # CONTINUER
    pg.wait_for_timeout(400)
    check("porte jaune : toujours ouverte après CONTINUER",
          st(pg)["mode"] == "play" and pg.evaluate(T + "tile('-1',15,12)") == "J", pg.evaluate(T + "tile('-1',15,12)"))
    check("aucune erreur JS (portes jaunes)", not errors, "; ".join(errors))
    ctx.close()

    print("== palais 2 : trou de l'étage 1 vers le sous-sol (L-1)")
    ctx, pg, errors = start(P2L)
    pg.evaluate(T + "tp('1',47,16)")
    pg.keyboard.down("ArrowRight")
    s = until(pg, lambda s: s["fallT"] > 0 or s["floor"] == "-1", 4000, 30)
    pg.keyboard.up("ArrowRight")
    check("trou : marcher dessus = on tombe (petit effet de chute)", s["fallT"] > 0 or s["floor"] == "-1", json.dumps([s["floor"], s["tx"], s["fallT"]]))
    s = until(pg, lambda s: s["floor"] == "-1" and s["fallT"] == 0, 4000)
    check("trou : arrivée au sous-sol, case -1 40,22, sans dégâts", s["floor"] == "-1" and (s["tx"], s["ty"]) == (40, 22) and s["hp"] == 20,
          json.dumps([s["floor"], s["tx"], s["ty"], s["hp"]]))
    pg.wait_for_timeout(800)
    check("trou : sens unique (on reste au sous-sol)", st(pg)["floor"] == "-1")
    check("aucune erreur JS (trou)", not errors, "; ".join(errors))
    ctx.close()

    print("== palais 2 : roi scorpion (L-1), 50 PV, retour à 50 après une mort, bijou, fin")
    ctx, pg, errors = start(P2L)
    pg.evaluate(T + "killAll('-1')")
    pg.evaluate(T + "tp('-1',23,12)")
    hold_key(pg, "ArrowDown", 60)
    pg.keyboard.press("Space")
    s = until(pg, lambda s: s["zboss"]["hp"] < 50, 3000)
    check("roi scorpion : une petite boule = 1 PV (50 → 49)", s["zboss"]["hp"] == 49 and s["zboss"]["awake"], json.dumps(s["zboss"]))
    pg.evaluate(T + "heal()")
    s = until(pg, lambda s: any(l["k"] == "poison" for l in s["lasers"]) or s["zboss"]["st"] in ("pinchW", "charge"), 8000)
    check("roi scorpion : il attaque (queue = poison, ou pinces)", any(l["k"] == "poison" for l in s["lasers"]) or s["zboss"]["st"] in ("pinchW", "charge"),
          json.dumps([s["zboss"], s["lasers"]]))
    pg.screenshot(path=str(shots / "test-p2-roi-1200.png"))
    pg.evaluate(T + "hitZ(20)")
    pg.evaluate(T + "die()")
    pg.wait_for_timeout(500)
    pg.evaluate("[...document.querySelectorAll('#card button')].find(b => b.textContent === 'REPRENDRE').click()")
    pg.wait_for_timeout(400)
    s = st(pg)
    check("roi scorpion : après une mort du héros, il retrouve ses 50 PV et sa place", s["zboss"]["hp"] == 50 and s["zboss"]["home"],
          json.dumps(s["zboss"]))
    pg.evaluate(T + "tp('-1',23,12)")
    pg.evaluate(T + "hitZ(49)")
    hold_key(pg, "ArrowDown", 60)
    for _ in range(12):
        pg.evaluate(T + "heal()")
        pg.keyboard.press("Space")
        pg.wait_for_timeout(250)
        if st(pg)["zboss"]["dead"]:
            break
    s = st(pg)
    kinds_ = [d["k"] for d in s["drops"]]
    check("roi scorpion vaincu : cœur entier + bijou", s["zboss"]["dead"] and "bijou" in kinds_ and "coeur-entier" in kinds_, json.dumps([s["zboss"], s["drops"]]))
    bj = [d for d in s["drops"] if d["k"] == "bijou"]
    if bj:  # tp en cases : (x / 32 - 0,5) pose le héros pile sur l'objet
        pg.evaluate(T + f"tp('-1',{bj[0]['x'] / 32 - 0.5},{bj[0]['y'] / 32 - 0.5})")
    s = until(pg, lambda s: s["finished"], 5000)
    check("bijou pris : 1 bijou, téléporté à l'entrée du palais 2 (étage 1, 40,4)",
          s["bijou"] == 1 and s["finished"] and s["floor"] == "1" and (s["tx"], s["ty"]) == (40, 4), json.dumps([s["bijou"], s["floor"], s["tx"], s["ty"]]))
    s = until(pg, lambda s: s["mode"] == "win", 8000)
    check("palais 2 : écran de fin « Bravo ! » avec les bijoux gagnés (palais 2 seul : 1 bijou sur 3)", s["mode"] == "win" and "Bravo" in pg.inner_text("#card")
          and "1 bijou sur 3" in pg.inner_text("#card"), pg.inner_text("#card")[:200])
    pg.screenshot(path=str(shots / "test-p2-fin-1200.png"))
    check("aucune erreur JS (roi scorpion)", not errors, "; ".join(errors))
    ctx.close()

    print("== palais 2 : Bonnet-Vert, épée contre un scorpion et le roi scorpion ; capsule au sol (390x780)")
    ctx, pg, errors = start("palais=2", 390, 780, True)
    sv = [a for a in st(pg)["ants"] if a["o"] == "25,3"][0]
    pg.evaluate(T + f"tp('1',{sv['x'] // 32},{sv['y'] // 32 + 2})")
    hold_key(pg, "ArrowUp", 60)
    for _ in range(8):
        pg.keyboard.press("Space")
        pg.wait_for_timeout(420)
        if not [a for a in st(pg)["ants"] if a["o"] == "25,3"]:
            break
    check("Bonnet-Vert : le scorpion vert tombe à l'épée", not [a for a in st(pg)["ants"] if a["o"] == "25,3"])
    pg.evaluate(T + "tp('1',52,26)")
    pg.wait_for_timeout(300)
    check("cachette 52,26 : capsule du Docteur L ramassée au contact", st(pg)["capsule"])
    pg.evaluate(T + "killAll('-1')")
    pg.evaluate(T + "tp('-1',23,12)")
    hold_key(pg, "ArrowDown", 60)
    s0 = st(pg)["zboss"]["hp"]
    for _ in range(4):
        hold_key(pg, "ArrowDown", 250)  # il garde ~2 cases de distance : Bonnet-Vert s'approche pour frapper
        pg.keyboard.press("Space")
        pg.wait_for_timeout(350)
    s = st(pg)
    check("Bonnet-Vert : l'épée blesse le roi scorpion (1 PV par coup)", s["zboss"]["hp"] < s0, json.dumps([s0, s["zboss"]]))
    pg.screenshot(path=str(shots / "test-p2-roi-390.png"))
    check("aucune erreur JS (Bonnet-Vert, palais 2)", not errors, "; ".join(errors))
    ctx.close()

    print("== porte violette : palais 2 (1 45,20, salle sans ennemi) et palais 1 (reine)")
    ctx, pg, errors = start(P2L)
    pg.evaluate(T + "tp('1',45,19)")
    pg.wait_for_timeout(150)
    s = hold_key(pg, "ArrowDown", 700)
    s = st(pg)
    check("palais 2 : on descend par la porte violette 45,20 sans la grande clé (case 45,21)",
          (s["tx"], s["ty"]) == (45, 21) and not s["bigkey"], json.dumps([s["tx"], s["ty"]]))
    check("palais 2 : la porte violette ne se referme pas sur une salle sans ennemi",
          pg.evaluate(T + "tile('1',45,20)") == "v", pg.evaluate(T + "tile('1',45,20)"))
    hold_key(pg, "ArrowUp", 700)
    s = st(pg)
    check("palais 2 : on peut ressortir (retour en 45,19 ou au-dessus)", s["ty"] <= 19 and s["tx"] == 45, json.dumps([s["tx"], s["ty"]]))
    check("aucune erreur JS (porte violette, palais 2)", not errors, "; ".join(errors))
    ctx.close()
    ctx, pg, errors = start("palais=1")
    pg.evaluate(T + "tp('1',19,3)")
    pg.wait_for_timeout(150)
    hold_key(pg, "ArrowRight", 1000)  # deux cases à 92 px/s : 500 ms ne suffisaient pas pour passer la porte
    s = st(pg)
    check("palais 1 : la porte violette de la reine (1 20,3) se referme toujours derrière le héros",
          s["tx"] >= 21 and pg.evaluate(T + "tile('1',20,3)") == "Z", json.dumps([s["tx"], s["ty"], pg.evaluate(T + "tile('1',20,3)")]))
    check("aucune erreur JS (porte violette, palais 1)", not errors, "; ".join(errors))
    ctx.close()

    # ---------- 10. étape 7 du palais 2 : écran de choix, essais, cœurs de départ, bijoux ----------
    def wait_reload(pg, ms=1500):
        pg.wait_for_timeout(300)
        pg.wait_for_load_state()
        pg.wait_for_timeout(ms)

    def until_mode(pg, m, ms=6000):
        for _ in range(ms // 200):
            if st(pg)["mode"] == m:
                break
            pg.wait_for_timeout(200)
        return st(pg)

    def saved_essais(pg):
        return pg.evaluate("(() => { const d = JSON.parse(localStorage.getItem(window.__palaisTest.state().saveKey) || 'null'); return d && d.essais; })()")

    print("== choix du palais et du héros, clavier 1200x800 (page sans paramètre)")
    ctx, pg, errors = new_page(browser, 1200, 800, False, query="")
    s = st(pg)
    check("sans paramètre : titre avec JOUER seul", s["mode"] == "title" and s["choix"] and title_menu(pg) == ["JOUER"], json.dumps(s["menu"]))
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(450)
    s = st(pg)
    check("JOUER : choix du palais (PALAIS 1, PALAIS 2, RETOUR ; jamais la salle d'essai)",
          s["titleView"] == "palais" and [m[:8] for m in s["menu"]] == ["PALAIS 1", "PALAIS 2", "RETOUR"] and s["menuSel"] == 0, json.dumps(s["menu"]))
    check("choix du palais : noms des palais", "Le palais des fourmis" in s["menu"][0] and "Le monde méchant" in s["menu"][1], json.dumps(s["menu"]))
    check("choix du palais : aucun bijou gagné (2 bijoux éteints)", pg.locator("#card img.non").count() == 2)
    pg.screenshot(path=str(shots / "test-choix-palais-1200.png"))
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(450)
    s = st(pg)
    check("PALAIS 2 : choix du héros (BONNET-VERT, L-1, RETOUR)",
          s["titleView"] == "heros" and s["menu"][0].startswith("BONNET-VERT") and s["menu"][1].startswith("L-1") and s["menu"][2] == "RETOUR"
          and "bouclier" in s["menu"][0] and "Canon" in s["menu"][1], json.dumps(s["menu"]))
    check("choix du héros : un sprite par héros", pg.locator("#card .btn.choix img").count() == 2)
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(450)
    check("RETOUR : revient au choix du palais", st(pg)["titleView"] == "palais")
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(450)
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("Enter")
    wait_reload(pg)
    s = st(pg)
    check("L-1 choisi : la page recharge en ?palais=2&heros=l-1 (go retiré) et la partie démarre",
          s["mode"] == "play" and s["palais"] == "2" and s["heros"] == "L-1" and "palais=2" in pg.url and "heros=l-1" in pg.url
          and "go=" not in pg.url, json.dumps([s["mode"], s["palais"], s["heros"], pg.url]))
    check("palais 2 : 10 essais affichés près des cœurs", s["essais"] == 10 and visible(pg, "#essais") and "10" in pg.inner_text("#essais"),
          pg.inner_text("#essais"))
    check("palais 2, L-1 : 10 cœurs", s["hp"] == 20 and s["max"] == 20, json.dumps([s["hp"], s["max"]]))
    pg.screenshot(path=str(shots / "test-hud-essais-1200.png"))
    pg.evaluate("window.__palaisTest.die()")
    pg.wait_for_timeout(450)
    s = st(pg)
    check("mort : un essai de moins (9), message, sauvegardé", s["essais"] == 9 and "9 essais" in pg.inner_text("#card") and saved_essais(pg) == 9,
          json.dumps([s["essais"], saved_essais(pg)]))
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    s = st(pg)
    check("mort : on reprend (point de sauvegarde), essais 9 dans le HUD", s["mode"] == "play" and "9" in pg.inner_text("#essais") and s["cp"] == s["saves"][0])
    pg.goto(URL)
    pg.wait_for_timeout(1200)
    s = st(pg)
    check("page sans paramètre : CONTINUER propose le dernier couple (palais 2 avec L-1)",
          title_menu(pg) == ["CONTINUER", "NOUVELLE PARTIE"] and "palais 2 avec L-1" in pg.inner_text("#card"), pg.inner_text("#card")[-200:])
    pg.keyboard.press("Enter")
    wait_reload(pg)
    s = st(pg)
    check("CONTINUER : palais 2 avec L-1 repris, 9 essais gardés", s["mode"] == "play" and s["palais"] == "2" and s["heros"] == "L-1" and s["essais"] == 9,
          json.dumps([s["mode"], s["palais"], s["heros"], s["essais"]]))
    pg.evaluate("window.__palaisTest.setEssais(1)")
    pg.evaluate("window.__palaisTest.die()")
    pg.wait_for_timeout(450)
    s = st(pg)
    check("dernier essai perdu : « Plus d'essais ! », sauvegarde du palais 2 effacée",
          s["essais"] == 0 and "Plus d'essais" in pg.inner_text("#card") and saved(pg) is None, json.dumps([s["essais"], s["menu"]]))
    pg.keyboard.press("Enter")
    wait_reload(pg)
    s = st(pg)
    check("RECOMMENCER : le palais 2 repart de zéro (10 essais, départ, temps 0)",
          s["mode"] == "play" and s["palais"] == "2" and s["essais"] == 10 and s["cp"] == s["saves"][0] and s["time"] < 5 and s["floor"] == "1",
          json.dumps([s["mode"], s["essais"], s["time"], s["floor"]]))
    check("aucune erreur JS (choix au clavier, essais)", not errors, "; ".join(errors))
    ctx.close()

    print("== choix à la manette, palais 2 avec Bonnet-Vert ; palais 1 sans essais")
    ctx, pg, errors = new_page(browser, 1200, 800, False, query="")
    pg.evaluate("__connect()")
    pg.wait_for_timeout(300)
    press(pg, 0)
    pg.wait_for_timeout(400)
    check("manette : bouton du bas = choix du palais", st(pg)["titleView"] == "palais")
    tap_dpad(pg, 13)
    check("manette : croix bas = PALAIS 2", st(pg)["menu"][st(pg)["menuSel"]].startswith("PALAIS 2"))
    pg.wait_for_timeout(300)
    press(pg, 0)
    pg.wait_for_timeout(400)
    check("manette : choix du héros, BONNET-VERT choisi d'abord", st(pg)["titleView"] == "heros" and st(pg)["menuSel"] == 0)
    pg.evaluate("__btn(0, true)")  # la page recharge pendant l'appui : pas de press() (le relâcher n'a plus de page)
    wait_reload(pg)
    s = st(pg)
    check("manette : palais 2 avec Bonnet-Vert, 10 cœurs au départ (plafond du héros gardé)",
          s["mode"] == "play" and s["palais"] == "2" and s["heros"] == "Bonnet-Vert" and s["hp"] == 20 and s["max"] == 20 and s["essais"] == 10,
          json.dumps([s["mode"], s["palais"], s["heros"], s["hp"], s["max"]]))
    check("aucune erreur JS (choix à la manette)", not errors, "; ".join(errors))
    ctx.close()
    ctx, pg, errors = new_page(browser, 1200, 800, False, query="palais=2&heros=l-1")
    s = st(pg)
    check("URL directe : titre du couple, JOUER part sans écran de choix",
          s["mode"] == "title" and not s["choix"] and title_menu(pg) == ["JOUER"], json.dumps(s["menu"]))
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    check("URL directe : JOUER = la partie", st(pg)["mode"] == "play" and st(pg)["palais"] == "2")
    ctx.close()
    ctx, pg, errors = new_page(browser, 1200, 800, False)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    s = st(pg)
    check("palais 1 : pas d'essais, 6 cœurs pour Bonnet-Vert", s["essais"] is None and not visible(pg, "#essais") and s["hp"] == 12 and s["max"] == 12,
          json.dumps([s["essais"], s["hp"], s["max"]]))
    pg.evaluate("window.__palaisTest.die()")
    pg.wait_for_timeout(450)
    check("palais 1 : la mort ne parle pas d'essais", "essai" not in pg.inner_text("#card").lower() and "Plus d" not in pg.inner_text("#card"))
    ctx.close()

    print("== choix au doigt 390x780, bijoux 1 puis 2 sur 3")
    ctx, pg, errors = new_page(browser, 390, 780, True, query="")
    pg.screenshot(path=str(shots / "test-choix-titre-390.png"))
    pg.get_by_text("JOUER", exact=True).first.tap()
    pg.wait_for_timeout(450)
    check("doigt : JOUER = choix du palais", st(pg)["titleView"] == "palais")
    pg.screenshot(path=str(shots / "test-choix-palais-390.png"))
    pg.tap("#pal-1")
    pg.wait_for_timeout(450)
    check("doigt : PALAIS 1 = choix du héros", st(pg)["titleView"] == "heros")
    pg.screenshot(path=str(shots / "test-choix-heros-390.png"))
    pg.tap("#her-bonnet-vert")
    wait_reload(pg)
    s = st(pg)
    check("doigt : palais 1 avec Bonnet-Vert", s["mode"] == "play" and s["palais"] == "1" and s["heros"] == "Bonnet-Vert", json.dumps([s["mode"], s["palais"]]))
    pg.evaluate("window.__palaisTest.fin()")
    s = until_mode(pg, "win", 8000)
    check("palais 1 fini seul : « 1 bijou sur 3 »", s["mode"] == "win" and "1 bijou sur 3" in pg.inner_text("#card") and s["bijoux"] == 1,
          pg.inner_text("#card")[:200])
    pg.goto(URL + "?palais=2&heros=l-1")
    pg.wait_for_timeout(1200)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    pg.evaluate("window.__palaisTest.fin()")
    s = until_mode(pg, "win", 8000)
    check("palais 1 + palais 2 : « 2 bijoux sur 3 »", s["mode"] == "win" and "2 bijoux sur 3" in pg.inner_text("#card") and s["bijoux"] == 2,
          pg.inner_text("#card")[:200])
    pg.goto(URL)
    pg.wait_for_timeout(1200)
    pg.get_by_text("NOUVELLE PARTIE", exact=True).first.tap()
    pg.wait_for_timeout(450)
    check("choix du palais : les 2 bijoux gagnés sont montrés", st(pg)["titleView"] == "palais" and pg.locator("#card img.non").count() == 0
          and "bijou gagné" in pg.inner_text("#card"))
    pg.screenshot(path=str(shots / "test-choix-bijoux-390.png"))
    check("aucune erreur JS (choix au doigt, bijoux)", not errors, "; ".join(errors))
    ctx.close()
    browser.close()

bad = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} vérifications OK")
sys.exit(1 if bad else 0)
