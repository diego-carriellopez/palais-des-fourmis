# palais-des-fourmis

A 2D top-down action-adventure game (in the spirit of the 2D Zelda games), built from hand drawings that my son
and I made on squared paper. The hero explores a multi-floor ant palace, fights ants, opens chests and locked doors,
pushes blocks, finds secret passages and faces the queen and king ants. A second palace ("the bad world",
originally a separate idea called "Projet Liberrty 3") adds a second playable hero, scorpions and new traps.

It is played on an Android tablet with touch controls or a Bluetooth gamepad, and on a desktop with the keyboard.
The in-game text and the design documents are in French.

![Hero selection](docs/screenshots/hero-select.png)
![Palace 1](docs/screenshots/palace1-room.png)
![Palace 2 boss](docs/screenshots/palace2-boss.png)

## How it works

- **One HTML file, no dependencies.** The whole game (HTML, CSS, JavaScript, canvas renderer) lives in
  `src/game.template.html`. `tools/build.py` injects the levels, the sprites and an embedded pixel font, checks the
  JavaScript syntax (`node --check`), and writes a single self-contained `dist/index.html` plus PWA files
  (manifest, network-first service worker, icons), so it installs as an app on the tablet.
- **Sprites and sound drawn in code.** Every sprite is drawn pixel by pixel in `src/sprites.js` (no image files);
  music and sound effects are synthesized with WebAudio.
- **Levels from photos of paper maps.** The drawings were photographed, and scripts in `tools/carte-v2/` and
  `tools/carte-p2/` rectify the photo, sample each grid cell's colour, classify it into a tile, and produce a
  plain-text level (one character per cell, one file per floor) plus `objets.txt` for contents and links.
  Doubtful cells were resolved by asking the "authors", recorded in `docs/TRANSCRIPTION.md`.
- **Level checker.** `tools/check_level.py` verifies shape, links between floors, and reachability with keys
  (every locked door has a reachable key first, save points are reachable). `tools/test_level.py` feeds it
  deliberately broken levels and checks each error is caught.
- **Input layer and end-to-end tests.** A single input layer merges keyboard, touch and the Gamepad API (mapped by
  button position, since some controllers swap A/B). `tools/test_input.py` drives the built game in headless
  Chromium (Playwright) through menus, saves, map, bosses and the end screen.
- **Built by a team of Claude Code agents.** `CLAUDE.md` and `.claude/agents/` define the roles: a storyteller
  that reads the drawings and prepares questions for the family, an artist, a builder, an architect (hosting,
  gamepad, performance) and a reviewer that validates each step without editing. The main session orchestrates
  and is the only one talking to me. Design decisions are logged with dates in `docs/GAME_DESIGN.md`.

## How to run

```sh
python3 tools/build.py                      # checks the levels, writes dist/index.html
python3 -m http.server 8080 --directory dist
# open http://localhost:8080 (add ?palais=2 for the second palace)
python3 tools/check_level.py data/palais-1/ # verify a level without building
python3 tools/test_level.py                 # level-checker tests
```

`node` is needed for the syntax check in `build.py`. The Playwright tests (`tools/test_input.py`,
`tools/test_manette.py`, screenshots with `tools/shot.py`) need `pip install playwright` and a Chromium.

## Context

Part of a home "agentic" system on a Raspberry Pi 4: each project is a git worktree on the Pi, served over
Tailscale (HTTPS via `tailscale serve`, here as a systemd user service, see `deploy/`), and developed with
Claude Code agents that share a Markdown knowledge base. The code was written by Claude Code as the coding agent,
under my direction and review; the game design, the maps and the numbers come from the paper drawings.

## Built with

JavaScript (Canvas 2D, WebAudio, Gamepad API, Service Worker), Python (build, level conversion and checks,
numpy/Pillow/scipy for the photo-to-grid scripts), Playwright for end-to-end tests, Claude Code subagents.

## Limitations

- The original drawings and photos are not included (family material), so the photo-to-level scripts cannot be
  re-run as-is and some documents refer to images that are not in this repository (`/aide/...`, `docs/*.jpg`).
- The second palace is still marked provisional in places; the block puzzles are not verified by the level checker.
- Single-file design is deliberate (simple to host and to read for an agent), but the file is large (~2,800 lines).
- Text and docs are in French only.
