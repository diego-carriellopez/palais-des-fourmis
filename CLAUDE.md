# Palais des fourmis : consignes pour Claude Code

## Le projet

Jeu d'aventure 2D vu de dessus (style Zelda), créé par Diego avec ses enfants à partir de dessins sur papier quadrillé. Lis `README.md` puis `docs/GAME_DESIGN.md` avant toute modification.

## Règles de travail

- Réponds en français. Diego parle souvent à l'oral : ses messages peuvent être mal transcrits. Reformule ce que tu as compris avant un gros changement.
- Les dessins dans `docs/` sont la source de vérité. En cas de doute sur le sens d'un symbole ou d'une couleur, regarde le dessin puis demande. N'invente pas.
- Ce que le dessin ne dit pas va dans la section « Questions ouvertes » de `docs/GAME_DESIGN.md`, pas dans le code en silence.
- Le jeu doit rester jouable au doigt sur une tablette Android (joystick, bouton épée, bouton objet) et au clavier.

## L'équipe d'agents

La session principale est le **chef d'orchestre** et le seul interlocuteur de Diego. Elle délègue aux agents de `.claude/agents/` :

| Agent | Rôle | Fichiers dont il est propriétaire |
|---|---|---|
| `conteur` | Lit les dessins, développe l'histoire et les scénarios, prépare les questions pour Diego | `docs/HISTOIRE.md`, décisions et questions de `docs/GAME_DESIGN.md` |
| `artiste` | Sprites, couleurs, interface, commandes tactiles, expérience de jeu | `docs/DIRECTION_ARTISTIQUE.md`, partie visuelle du jeu |
| `builder` | Logique du jeu, format de niveau, outils de `tools/` | logique de `src/game.template.html`, `data/`, `tools/` |
| `architecte` | Structure, hébergement sur le Pi, manette, performance | `docs/ARCHITECTURE.md`, `deploy/`, `docs/PI_SETUP.md` |
| `reviewer` | Valide chaque étape (verdict VALIDÉ / À CORRIGER), ne modifie rien | — |

Déroulé d'une étape de `docs/ROADMAP.md` :

1. **Comprendre** : le `conteur` lit les dessins et rend ce qu'il a compris, ses propositions et ses questions. La session principale pose les questions à Diego **une par une**, puis transmet les réponses au conteur, qui les note.
2. **Concevoir** : l'`architecte` (structure, format, entrées) et/ou l'`artiste` (visuel) proposent ; Diego valide ce qui change le jeu.
3. **Construire** : le `builder`, puis l'`artiste` pour le visuel, ou l'`architecte` pour le déploiement et la manette.
4. **Valider** : le `reviewer` relit. S'il dit À CORRIGER, renvoyer à l'agent concerné, puis relire à nouveau.
5. **Présenter** : la session principale dit à Diego ce qui a changé, ce qui a été testé, ce qu'il doit tester sur la tablette (`https://<pi-hostname>:8443`), et demande s'il faut faire un commit.

Les agents qui écrivent dans `src/game.template.html` (builder, artiste, architecte) ne travaillent **jamais en même temps** : un seul fichier, une seule main à la fois. Le conteur et le reviewer peuvent travailler en parallèle des autres.

Captures d'écran : `.venv/bin/python tools/shot.py shots/x.png [--size 1200x800] [--keys "Enter,ArrowRight*30"]` (Playwright dans `.venv`, Chromium du système). Si `.venv` manque : `uv venv .venv && uv pip install --python .venv/bin/python playwright`.

## Technique

- Tout le jeu tient dans `src/game.template.html` : HTML, CSS et JavaScript sans bibliothèque ni étape de build. Ne l'éclate en plusieurs fichiers que si on te le demande.
- Les palais (`data/palais-*/`) sont injectés à la place de `__LEVELS__` par `tools/build.py` (choix par l'URL : `?palais=2`). Après chaque modification : `python3 tools/build.py` (il vérifie aussi la syntaxe JavaScript).
- Les sprites sont dessinés en code, au pixel, sans fichier image, dans `src/sprites.js` (`PalaisArt.buildArt()`, liste des sprites en tête du fichier ; démonstration : `art/prototype/style.html`). Garde ce style.
- `tools/build.py` colle `src/sprites.js` à la place du marqueur `/*__SPRITES__*/` du `<script>` du modèle (un seul HTML, sans réseau, `node --check` sur le script final) et en copie une version à jour dans `dist/aide/` avec la planche.
- Écran de jeu : cases de 32 px CSS (`T`), canvas net en haute densité (`GP` pixels physiques entiers par pixel du jeu, canvas peint à la résolution du jeu puis agrandi sans lissage). Le monde est une grille ; les collisions passent par `solidTile`, `moveEnt` et `boxHits`.
- Le jeu est servi par `python3 -m http.server` depuis `dist/` (service `palais.service`, HTTPS via `tailscale serve` sur le port 8443). Pas de serveur à écrire. Chaque `tools/build.py` est en ligne immédiatement : il suffit de rafraîchir la tablette.
- Pas de dépendance réseau au lancement : la police pixel (`src/fonts/`) est embarquée par `build.py`.
- Application installable (PWA) : `build.py` produit aussi `dist/manifest.webmanifest`, `dist/sw.js` (réseau d'abord, version = hash du contenu) et `dist/icons/` (copiés de `src/icons/`, générés par `tools/make_icons.py`). Voir `docs/ARCHITECTURE.md`.
- Entrées : une seule couche `input` (clavier, tactile, manette par **position** de bouton) ; à tester avec `.venv/bin/python tools/test_input.py` après tout changement des commandes ou des menus.

## Format du niveau (v2)

`data/palais-1/` : un fichier texte par étage (`etage-m1.txt`, `etage-rc.txt`, `etage-1.txt`, `etage-2.txt`, une case = un caractère, mêmes coordonnées x,y que la feuille) et `objets.txt` (contenus, liens escalier/échelle, départ, fin).
Légende des caractères et JSON injecté : `docs/ARCHITECTURE.md`, « Format de niveau v2 ». Transcription de la photo et cases douteuses : `docs/TRANSCRIPTION.md` ; pour corriger une case, modifier `tools/carte-v2/master.txt` puis `.venv/bin/python tools/carte-v2/split.py`.
`python3 tools/check_level.py data/palais-1/` vérifie tout (clés avant portes, grande clé sans porte noire, liens). `tools/build.py` construit `data/palais-1` par défaut ; l'ancien niveau v1 (`data/level-v1.json`) reste constructible en le passant en argument.

## Vérifier son travail

- Lance `python3 tools/build.py` : la syntaxe doit passer.
- Ouvre le jeu et joue la partie concernée. Si Chromium et Playwright sont disponibles sur le Pi, fais une capture d'écran avec une fenêtre de téléphone (390 x 780) ; sinon demande à Diego de tester sur la tablette.
- Dis clairement ce que tu as testé et ce que tu n'as pas pu tester.

## À ne pas faire

- Ne remplace pas les dessins par une interprétation libre. Les nombres et les noms écrits sur la carte sont ceux de Diego.
- Ne supprime pas `docs/carte-*.jpg` ni `data/level-v1.json`.
- Ne fais pas de commit ni de push sans que Diego le demande. Le projet vit dans le repo privé `agent-one`, branche `palais-des-fourmis` (worktree `~/pi/agent-one-palais`) : ne change jamais de branche dans ce dossier.
- Les commits sont en anglais ; les documents du jeu en français.
