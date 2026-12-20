# Architecture

Document de l'`architecte`.

## Manette

- Manette Bluetooth appairée à la **tablette** (pas au Pi) : le jeu la lit dans le navigateur avec l'API Gamepad, d'où le HTTPS (port 8443).
- Modèle : **8BitDo Ultimate 2 Bluetooth Controller, modèle 80ND** (confirmé par Diego le 19/12/2026).
- Relevé du 19/12/2026 (Chrome 159 sous Linux, manette en mode Switch) : elle se présente comme « Nintendo Switch Pro Controller », **mapping standard**, 17 boutons et 4 axes. Boutons : 0 bas, 1 droite, 3 haut, 4-7 bumpers et gâchettes, 8 select, 9 start, 16 home, conformes à la disposition par position. Second relevé (même jour) : stick gauche sur les axes 0 et 1 (zone morte nette, repos à ±0,02), croix sur les boutons 12 à 15, conformes. Seul le bouton 2 (gauche) n'a pas encore été pressé. Un clavier Logitech K400 Plus apparaissait aussi comme « manette », sans mapping : le jeu ignore les appareils non standard dès qu'une manette standard est connectée.
- Les manettes 8BitDo ont plusieurs modes (Switch, X-input, D-input ou Android) et leurs lettres suivent souvent la disposition Nintendo : le **A est à droite et le B en bas**, l'inverse d'une manette Xbox. Le jeu doit donc raisonner par **position** (bouton du bas = index 0 du mapping standard) et non par lettre, et l'interface doit dessiner la position du bouton plutôt qu'une lettre.
- Mode de la manette : choisir le mode Android/D-input ou X-input selon la notice de la manette, et garder celui où `https://<pi-hostname>:8443/manette.html` affiche **mapping : standard**. Le mode Switch donne déjà un mapping standard sur Chrome pour Linux (relevé ci-dessus) ; le relevé sur la tablette Android reste à faire.
- Page de test : `dist/manette.html` (source `src/manette.html`) affiche `navigator.getGamepads()` en direct (id, mapping, boutons, axes).

### Couche d'entrées unique `input` (dans `src/game.template.html`, section « entrées »)

Tous les appareils écrivent dans les mêmes variables du jeu : `keys` (clavier), `jx/jy` (joystick tactile), `gx/gy` (manette), `attackReq`, `useReq`, `cycleItem()`, `pauseGame()`, `openMap()`. Aucune règle de jeu ne dépend de l'appareil. La manette est lue à chaque image (`input.poll`, appelé au début de `frame`), sur front montant (un appui = une action).

| Action | Manette (mapping « standard », par **position**) | Clavier | Tactile |
|---|---|---|---|
| Bouger | stick gauche (zone morte radiale 0,25, puis remis à l'échelle) ou croix (boutons 12 à 15) | flèches / ZQSD | joystick |
| Épée | bouton du **bas** (0) | Espace, J, X, Entrée | ÉPÉE |
| Objet | bouton de **droite** (1) | E | carré orange |
| Changer d'objet | bouton de **gauche** (2), gâchettes 4, 5, 6, 7 | R | petit bouton `>` |
| Pause / reprendre | Start (9) | Échap, P | bouton « Pause » du HUD |
| Son : tout → sans musique → muet | pause, bouton **SON : …** (croix puis bas (0) ; on reste en pause) | N (partout) | bouton haut-parleur du HUD, à gauche de « Pause » ; bouton SON de la pause |
| Carte (ouvrir / fermer) | bouton du **haut** (3) ; fermer aussi : bas (0), droite (1) ; Start (9) : fermer et ouvrir la pause | M ; fermer aussi : Échap, Entrée, Espace ; P : fermer et ouvrir la pause | bouton « Carte » du HUD (la mini-carte) ; RETOUR AU JEU |
| Carte : changer d'étage | croix/stick gauche-droite, gâchettes 4/6 (précédent), 5/7 (suivant) | flèches gauche/droite | toucher l'onglet -1 / RC / 1 / 2 |
| Menus (titre, mort, fin, pause) | croix/stick : choisir ; bas (0) : valider ; Start : valider (pause : reprendre) | flèches ; Entrée/Espace | toucher le bouton |
| Pause : objets | croix gauche/droite sur la ligne des objets, bas (0) : choisir et reprendre le jeu ; gauche (2) ou gâchettes : changer ; haut (3) : carte | flèches, Entrée (choisir et reprendre) ; R : changer ; M : carte | toucher l'objet (choisir et reprendre) ; bouton CARTE |

- Select (8), sticks cliqués (10, 11), Home (16) : libres. Bouton du haut (3) : carte (étape 6, 20/12/2026). Boutons au-delà de 17 (palettes arrière, etc.) : ignorés.
- Plusieurs manettes : leurs boutons sont fusionnés (OU), le stick le plus incliné l'emporte.
- **Repli si `mapping !== "standard"`** : message « boutons non standard » ; on garde les mêmes numéros 0 à 7 (probable mais pas garanti), Start = 9 ou 11, stick = axes 0/1, croix = boutons 12 à 15 s'ils existent, sinon chapeau (« hat ») sur l'axe 9 (valeurs -1 … 1 par pas de 2/7, neutre au-delà de 1). Si un bouton manque, changer de mode sur la manette.
- Garde de 0,35 s après l'ouverture d'un menu : un coup d'épée martelé au moment de la mort ne relance pas la partie.
- Connexion à chaud : `gamepadconnected` → message « Manette connectée » ; déconnexion → pause et message.
- L'interface suit l'appareil utilisé en dernier (classe `dev-touch` / `dev-kbd` / `dev-pad` sur `<body>`) : avec la manette, le joystick et les boutons tactiles sont masqués et l'aide dessine un losange de 4 ronds avec le bon rond allumé (jamais de lettre) ; toucher l'écran les réaffiche. Messages système (manette, nouvelle version) dans `#note`, au-dessus des menus.
- Pause : Start, Échap, P, bouton « Pause » du HUD, et automatiquement quand l'appli passe en arrière-plan. La pause fige tout (`mode='pause'`, `update` n'est pas appelé).
- Carte (étape 6) : `mode='map'`, figé comme la pause. Ouverte depuis le jeu, elle revient au jeu ; ouverte depuis la pause (bouton CARTE ou bouton du haut / M), elle revient à la pause (bouton « RETOUR », CARTE resélectionné). Start (ou P) dans la carte la ferme et ouvre la pause (Diego, 20/12/2026) ; si elle venait de la pause, on y revient comme avec RETOUR. Une manette déconnectée pendant la carte : le jeu reste figé, on ferme la carte au doigt ou au clavier. Une pression = une action : le bouton qui ferme la carte ne frappe pas (fronts montants ; touche tenue ignorée par `menuKey`).
- Mini-carte : l'étage courant pré-rendu à 3 pixels par case dans un canvas caché (`miniPre`), refait seulement quand `mapVer` change (salle découverte, porte ouverte, coffre ouvert, mur cassé) ou à un changement d'étage ; la fenêtre de 24 × 18 cases autour du héros est recopiée quand le héros change de case ou clignote (3 fois par seconde).
- Limite connue : Chrome ne compte pas toujours un appui de manette comme un geste de l'utilisateur. Le jeu essaie quand même de démarrer le son au premier bouton de manette ; s'il reste bloqué, le message « Pour le son : touche l'écran une fois. » s'affiche une fois et le son part au premier toucher (ou touche du clavier). Le bouton « Installer » se touche du doigt.
- `window.__palaisTest` (lecture de l'état et `die()`) sert uniquement à `tools/test_input.py`.

### Sauvegarde (étape 7, choix A + C de Diego, 20/12/2026)

- `localStorage`, une entrée par palais : clé `palais-sauvegarde:<id du niveau>` (`palais-1`, `palais-2`, `level-v1`) ; marche hors ligne dans l'appli installée. Le réglage des effets (`palais-fx`) reste à part.
- JSON versionné `{v:1, id, date, cp:[étage,x,y], hp, max, inv:{…}, magic, sel, time, fin, won, blue, bosses:[[étage,genre,x,y]], fl:{étage:{open, chests, pots, ants, potions, drops, rooms, cells}}}`. Tout est repéré par des cases `x,y` (portes à clé ouvertes et murs secrets cassés = cases `r`/`n`/`s` du plan devenues du sol ; coffres ouverts ; pots cassés ; fourmis du plan vaincues par leur case de départ ; potions prises ; objets laissés au sol comme une clé ou le bijou ; une case par salle vue) : une sauvegarde reste lisible si le plan change un peu, une case qui ne correspond plus est ignorée.
- Pas sauvegardés : position exacte (on repart du dernier point de sauvegarde), blocs verts (reviennent à leur place), portes violettes (se rouvrent), petites fourmis de la reine, butin au hasard au sol. On repart avec les cœurs pleins.
- Écriture : à chaque objet reçu, coffre, porte, pot, fourmi du plan, boss, mur cassé (regroupées sur 0,4 s), et tout de suite au changement d'étage, au point de sauvegarde, en pause, quand l'appli passe en arrière-plan (`visibilitychange`, `pagehide`), à la fin du palais, et toutes les 15 s de jeu. Rien n'est écrit tant qu'on est sur l'écran titre.
- Lecture : JSON illisible, autre `v`, autre `id` ou forme inattendue → ignoré (titre avec JOUER seul). Chaque valeur est vérifiée (type, bornes, case du plan) avant d'être appliquée ; si l'application échouait quand même, la sauvegarde est mise de côté (`…:illisible`) et la page se recharge.
- Écran titre : avec une sauvegarde, CONTINUER (choisi d'abord) et NOUVELLE PARTIE, qui demande « Nouvelle partie ? » avec NON, RETOUR choisi d'abord et OUI, EFFACER (garde de 0,35 s des menus) ; INSTALLER L'APPLI inchangé. Mort et CONTINUER : `respawn()` (dernier point touché, boss encore vivants remis à neuf et à leur place, petites fourmis effacées). Les escaliers roses ne sont plus des points de reprise (ils soignent toujours de 2 cœurs).

### Son et musique (étape 7, choix C de Diego, 20/12/2026)

Section « son et musique » de `src/game.template.html` (objet `AUD`) ; palette de sons, airs et réglage : `docs/DIRECTION_ARTISTIQUE.md`, section 6.

- **Tout est synthétisé** avec WebAudio (oscillateurs, timbres doux et ondes « pulse » par `PeriodicWave`, une seconde de bruit blanc partagée, réponse de réverbération de 2,2 s générée une fois par contexte dans `AUD.build`) : aucun fichier, aucune requête réseau.
- **Graphe** : bruitages → `sfxBus` ; chaque air → une piste par rôle (mélodie, contre-chant, nappe, arpège, basse, batterie : gain + panoramique stéréo) → son gain (fondu) → `musBus` → `musDuck` (pause et carte : 30 %) → `master` → passe-bas 6,5 kHz → compresseur-limiteur (seuil −14 dB, ratio 12) → sortie. Mélodie, contre-chant et arpège passent aussi par l'écho de l'air (retard d'une croche bouclé sur un passe-bas, dans le gain de l'air, donc il suit le fondu) ; `musDuck` et `sfxBus` envoient un peu de signal à la réverbération commune (`ConvolverNode`), qui revient dans `master`. Volumes des bus : `AUD.MUSV`, `AUD.SFXV`.
- **Démarrage** : l'`AudioContext` n'est créé qu'au premier geste (`pointerdown` ou `keydown` en capture, `AUD.unlock`) ; un front montant de bouton de manette (`input.poll`) essaie aussi (voir la limite connue ci-dessus).
- **Bruitages** : `snd('nom')` (table `SFX`), quelques nœuds par son, rien si muet ou si le contexte ne tourne pas. L'ancienne `sfx(f,d,type,vol,slide)` reste pour les petits sons sans nom (même bus, adoucie).
- **Musique** : séquenceur à anticipation : `setInterval` de 40 ms qui pose sur l'horloge de l'`AudioContext` les croches des 0,25 s à venir (`AUD.sched`, `songStep`) ; s'il prend du retard (onglet ralenti), il saute au lieu de rattraper. À chaque image, `audioTick()` ne fait que choisir l'air (titre, étage, boss réveillé de l'étage, fin, rien à la mort) et lance un fondu s'il change. Airs dans `SONGS` (pistes en croches, 16 mesures, un accord par mesure), moments du jeu dans `TUNE` (air, transposition, tempo, instruments et motifs propres : les trois étages jouent le même thème orchestré autrement ; le roi a son air) ; `makeSong` prépare un air, `songStep` pose une croche, instruments dans `INS` (2 à 5 nœuds par note, arrêtés à la fin de leur son).
- **Arrière-plan** : `visibilitychange` suspend le contexte (silence, plus aucun calcul) et le reprend au retour.
- **Réglage** : `AUD.mode` 0 tout, 1 sans musique (l'air est arrêté, pas seulement coupé), 2 muet ; `setSnd()` (touche N, bouton `#sndb` du HUD, bouton `#sndp` de la pause), mémorisé dans `localStorage` (`palais-son`).
- **Tests** : `window.__palaisTest.audio()` (état du contexte, réglage, air, notes et bruitages posés, erreurs audio), `wakeKing()` (air du roi) ; `tools/test_input.py`, section 7. `window.__palaisTest.renderWav(air, secondes)` rend un air (ou `'bruitages'`) dans un `OfflineAudioContext` : `tools/sons.py` écrit `dist/aide/musique-*.wav` (stéréo, avec crête et niveau RMS), `bruitages.wav` et la page `dist/aide/sons.html`.

## Application installable (PWA)

Décision de Diego (19/12/2026) : application web installable servie par le Pi, sur Tailscale uniquement ; pas d'APK, pas de publication.

- `dist/manifest.webmanifest` (source `src/manifest.webmanifest`) : « Palais des fourmis », nom court « Palais », `display: fullscreen`, couleurs `#0d0b10`, icônes 192, 512 et 512 « maskable ». `http.server` (Python 3.13) le sert en `application/manifest+json` grâce à l'extension `.webmanifest`.
- **Orientation `any`** (et non `landscape`) : le jeu est conçu et testé en portrait sur téléphone (390 × 780) et marche aussi en paysage (844 × 390, 1200 × 800) ; forcer le paysage obligerait à tourner un téléphone et empêcherait de tenir la tablette en portrait pour jouer au doigt. Avec la manette, on tourne simplement la tablette en paysage.
- Icônes : Bonnet-Vert sur le sol du rez-de-chaussée, rendues à partir de `src/sprites.js` par `tools/make_icons.py` (Playwright) dans `src/icons/` (PNG générés, versionnés) ; `build.py` les copie dans `dist/icons/`. Relancer le script si le héros ou le sol changent.
- Police : `Press Start 2P` (licence OFL, `src/fonts/`) embarquée en base64 par `build.py` à la place de `/*__FONT__*/` ; plus d'appel à Google Fonts. Les phrases utilisent la police système (Roboto sur Android). Le jeu ne fait plus aucune requête réseau au lancement.
- `<meta charset="utf-8">` en tête : `http.server` n'envoie pas de charset, sans lui les accents s'affichaient mal.
- Service worker `dist/sw.js` (source `src/sw.js`), stratégie **réseau d'abord** : en ligne, chaque requête va au Pi (sans cache HTTP) et la réponse est rangée dans le cache ; si le réseau échoue ou ne répond pas en 4 s, on sert le cache ; une navigation vers la racine (`./`, `index.html`) retombe sur `index.html`, toute autre page absente du cache reçoit une page « Hors ligne ». Le cache se limite à la coquille du jeu : `./`, `index.html`, le manifest, les icônes et `manette.html` (mis en cache à l'installation, rafraîchis à chaque visite en ligne). Les pages d'aide (`aide/`, grosses images) ne sont jamais mises en cache.
- **Mises à jour** : `build.py` calcule `VERSION` = 10 premiers caractères du SHA-256 de (HTML, manifest, sw.js source, icônes) et l'injecte dans `sw.js` (`__VERSION__`, nom du cache `palais-<VERSION>`) et dans le jeu (`__BUILD__`, affiché en bas des menus : « version … »). Ouvrir l'appli en ligne charge donc toujours le dernier build ; le nouveau service worker remplace l'ancien et efface l'ancien cache. Si l'appli était restée ouverte pendant un build, elle revérifie au retour au premier plan et affiche « Nouvelle version : touche pour recharger ».
- Bouton « INSTALLER L'APPLI » sur l'écran titre quand Chrome envoie `beforeinstallprompt` (masqué une fois installée). Sinon : menu ⋮ de Chrome (voir `docs/PI_SETUP.md`).
- Test automatique : `.venv/bin/python tools/test_input.py [--url https://<pi-hostname>:8443/]` (types MIME, manifest et installabilité par le protocole DevTools, hors ligne après une visite, fausse manette, clavier, tactile, carte et menu des objets, sauvegarde, son ; 295 vérifications).

## Déploiement

Voir `docs/PI_SETUP.md`, section 2.

## Format de niveau v2 (validé par Diego le 19/12/2026 : étages séparés)

### Fichiers
```
data/palais-1/
  etage-m1.txt  etage-rc.txt  etage-1.txt  etage-2.txt   (une case = un caractère)
  objets.txt                                              (contenus, liens, fin)
tools/level_v2.py    analyse le texte ; convertit aussi un .json v1 en v2 (sans dépendance)
tools/check_level.py vérifie le niveau
tools/build.py       accepte data/palais-1/ ou un .json v1 ; produit toujours dist/index.html
```
Les quatre étages ont la même taille et les mêmes coordonnées que la feuille (« RC 12,5 » = la même case que sur la photo). Chaque ligne commence par son numéro (`05|`), une règle de colonnes en tête (`   0123…`) ; le lecteur ignore ces repères.

### Légende
| Car. | Terrain | Car. | Objet (une case) |
|---|---|---|---|
| `#` | mur | `E` | entrée |
| `.` | sol (couleur de l'étage du fichier) | `P` | pot |
| ` ` | vide, hors palais | `C` | coffre |
| `t` | tapis | `T` | tourelle |
| `b` | bloc bleu qui sort du sol | `G` | bloc vert à pousser |
| `v` | porte violette qui se referme | `O` | orbe |
| `r` | porte rouge (petite clé) | `M` | potion de magie |
| `n` | porte noire (grande clé) | `2` `3` `5` | fourmi jeune, ado, adulte (= coups d'épée) |
| `@` | escalier rose | `R` | reine (bloc 2x2) |
| `s` | passage secret : mur qui se casse à la bombe | | |
| `H` | échelle | `K` | roi (bloc 2x2) |

### objets.txt (une ligne par élément, `#` commentaire)
- objet : `ÉTAGE x,y type contenu` (ÉTAGE ∈ -1 RC 1 2 ; type ∈ coffre pot fourmi2 fourmi3 fourmi5 reine roi … ; le type est vérifié contre le caractère de la case, garde-fou contre les fautes de transcription orale)
- lien : `lien escalier|echelle ÉTAGE x,y <-> ÉTAGE x,y` (deux sens)
- départ : `depart ÉTAGE x,y` (obligatoire ; la téléportation de fin y ramène). Il peut y avoir plusieurs cases `E` (la carte v2 en a deux).
- fin : `fin roi bijou -> entree`
- point de sauvegarde (étape 7, 20/12/2026) : `sauvegarde ÉTAGE x,y` (facultatif, plusieurs possibles). Le départ en est toujours un. La case doit être du sol libre (`.`, `t` ou `E` : pas de porte, d'escalier, d'échelle, de bloc bleu, ni d'objet) et atteignable depuis le départ. Dans le jeu : marcher dessus sauvegarde la partie (« Partie sauvegardée ») et en fait le point de reprise (mort, CONTINUER) ; un bloc vert ne peut pas y être poussé. Palais 1 : `sauvegarde 1 17,3`, juste avant la porte violette de la reine (image `/aide/sauvegarde-reine.png`).

Contenus : `rien piece coeur coeur-entier morceau-coeur bombe fleche:N magie bijou petite-cle grande-cle bottes arc hasard` (`hasard` = un butin ordinaire tiré au sort à l'ouverture : pièce, cœur, bombe, 5 flèches ou magie). Fourmi sans ligne = butin au hasard comme aujourd'hui.

### JSON injecté (un par palais, dans `LEVELS` à la place de `__LEVELS__`)
`{version:2, w, h, floors:{"-1":[…],"RC":[…],"1":[…],"2":[…]}, objs:[{f,x,y,k,c}], links:[…], depart:{f,x,y}, fin:{…}, saves:[{f,x,y}], secrets:[{f,x,y}], id, auto:bool}` (`id` = nom du dossier, ex. `palais-1`, ou `level-v1` : clé de la sauvegarde du navigateur). Toujours un seul HTML, `node --check` conservé ; build.py lance check_level et s'arrête sur erreur bloquante.

### Adaptation du jeu (minimale)
- `grid = grids[cur]` au changement d'étage ; `solidTile`, `moveEnt`, `boxHits` inchangés.
- Entités rangées par étage ; au changement d'étage on remplace les références et `staticDirty=true`.
- Couleur du sol = étage du fichier (`floorKind` disparaît).
- Case `@`/`H` liée : changement d'étage, héros posé sur la case d'arrivée, lien bloqué tant qu'il n'a pas quitté cette case.
- `r`/`n` solides ; pousser contre avec la bonne clé → la case devient `.`.
- `setup()` lit `objs` ; la génération au hasard (fourmis, coffres) n'est gardée que si `auto`.

### Niveau v1
`python3 tools/build.py data/level-v1.json` le convertit en mémoire, sur un seul étage RC : `o y d`→`.`, `X`→`v`, `S`→`@` sans lien (point de reprise), `B`→`b`, `r`→`.`, entités → objets, `auto:true`. Un seul chemin de code ; perte connue : une seule couleur de sol.

### check_level.py (messages « étage RC, case 12,5 : … »)
- Forme : étages de même taille, caractères connus, une ligne `depart` sur une case marchable (au moins un `E`, sinon avertissement), reine/roi en blocs 2x2 complets.
- objets.txt : chaque ligne tombe sur le bon caractère ; `C` sans contenu = erreur, `P` sans contenu = avertissement ; contenus connus.
- Liens : chaque `@`/`H` a un lien ; un lien relie deux cases du même type.
- Atteignabilité avec clés : parcours depuis le départ en suivant les liens, ramassage des clés atteignables, petite clé → une porte rouge, grande clé → portes noires, jusqu'à point fixe. Erreurs : porte sans clé possible, clé derrière sa propre porte, roi/reine/coffre inatteignables, point de sauvegarde hors du sol atteignable ; sol isolé = avertissement. Blocs bleus, verts et portes violettes considérés franchissables (le puzzle n'est pas résolu, le signaler).

### Éléments du palais 2 (format, 20/12/2026, builder ; gérés par le jeu depuis les étapes 5-6, voir plus bas)
Ajoutés à `tools/level_v2.py` et `tools/check_level.py` (préparation de l'étape 6). Aucun ne change le JSON du palais 1, de `essai-v2` ni du v1 (vérifié octet par octet) : les champs nouveaux n'apparaissent que s'il y a des éléments.

| Car. | Élément | Dans `objets.txt` | Dans le JSON injecté |
|---|---|---|---|
| `V` | scorpion vert (marche et pince, 3 PV) | `ÉTAGE x,y scorpion-vert [contenu]` | `objs` : `{f,x,y,k:"scorpion-vert",c}` (case remplacée par `.` dans `floors`) |
| `S` | scorpion rose (crache du poison, 3 PV) | `ÉTAGE x,y scorpion-rose [contenu]` | `objs` : `{f,x,y,k:"scorpion-rose",c}` |
| `Z` | roi scorpion, bloc 2×2 complet comme `R`/`K` (50 PV) | `ÉTAGE x,y roi-scorpion [contenu]` (x,y = case en haut à gauche) | `objs` : `{f,x,y,k:"roi-scorpion",c}`, x,y en haut à gauche ; les 4 cases deviennent `.` |
| `*` | objet posé au sol (clé, morceau de cœur…), ramassé en marchant dessus | `ÉTAGE x,y sol CONTENU` (contenu **obligatoire**, sinon erreur) | `objs` : `{f,x,y,k:"sol",c:"petite-cle"}` |
| `^` | piège à pics (terrain marchable) | — | reste `^` dans `floors` ; liste `pieges:[{f,x,y}]` |
| `j` | porte jaune : s'ouvre quand une salle voisine est vidée | — | reste `j` dans `floors` ; liste `jaunes:[{f,x,y,salles:[[{x,y},…],…]}]` (une entrée par case `j`) |
| `D` | trou (bloc de cases `D`) : on tombe à l'étage dessous | `lien trou ÉTAGE x,y -> ÉTAGE x,y` (sens unique, `->`) | reste `D` dans `floors` ; liste `trous:[{f,x,y,vers:{f,x,y}}]` (une entrée par case `D` du bloc) ; **pas** dans `links` |

- `fin roi-scorpion bijou -> entree` : le boss de fin doit être `reine`, `roi` ou `roi-scorpion` (sinon erreur) et exister dans les étages. JSON : `fin:{boss:"roi-scorpion",objet:"bijou",vers:"entree"}` comme au palais 1.
- Échelles proposées (palais 2) : rien de nouveau, `H` + `lien echelle ÉTAGE x,y <-> ÉTAGE x,y` (deux sens).
- **Trou** : `lien trou` nomme une case `D` quelconque du bloc ; toutes les cases `D` reliées (4 voisins) mènent à l'arrivée. L'arrivée doit être une case marchable sans objet (`. t b v @ H E`, comme le départ). Un trou sans lien = erreur ; deux liens sur le même trou = erreur ; `<->` sur un trou = erreur.
- **Porte jaune** : cases `j` voisines = une seule porte (la porte 38,33-35 du palais 2 compte pour une). Chaque côté de la porte est une salle : les cases `. t b E ^` reliées sans passer par un mur, une porte (`r n v j`), un passage secret, un escalier, une échelle ni un trou. `salles` = pour chaque côté qui a des ennemis, la liste des cases de départ de ses ennemis (`fourmi2/3/5`, scorpions, reine, roi, roi scorpion ; case en haut à gauche pour un boss). Règle à brancher : la porte (toutes ses cases) devient `.` dès que **tous les ennemis d'une des listes** sont morts (le jeu retrouve une fourmi par sa case de départ, `a.o = "x,y"`). Une porte sans aucun ennemi : avertissement.
- Compatibilité avec le jeu actuel (lu, pas modifié) : `setup()` ignore les `k` inconnus (scorpions, roi scorpion et objets au sol n'apparaissent pas) ; `^`, `j`, `D` ne sont pas solides pour `wallTileAt` et sont dessinés comme du sol ; `trous`, `jaunes`, `pieges` sont ignorés ; avec `fin.boss = "roi-scorpion"` le palais ne se termine jamais (aucun boss ne correspond). Pièges pour le builder du jeu : (1) ne **pas** mettre les trous dans `LINKS` (il relie les deux sens : l'arrivée renverrait en haut) ; (2) ajouter les arrivées `trous[].vers` aux points de départ du calcul des cachettes (`FL[f].hidden`), sinon une zone atteinte seulement par un trou serait dessinée comme du mur ; (3) `Z` est déjà utilisé **dans la grille du jeu** pour la porte violette fermée : le roi scorpion n'y est jamais écrit (les objets deviennent `.`), garder ainsi ; (4) `S` scorpion rose ≠ `s` passage secret (la casse compte).
- Conflits de caractères : aucun avec la légende v2 ni le palais 1 (aucun `V S Z * ^ j D` dans `data/palais-1/`). Le v1 utilise `S` (escalier) et `d`, mais il est converti par `V1_TILES` et jamais lu avec la légende v2. Les lettres `d w B` de `tools/carte-p2/master.txt` sont des classes de la photo, pas du format.
- `check_level.py` : scorpions franchissables (on les tue), pièges franchissables (info), trou = un seul voisin, son arrivée ; porte jaune fermée tant qu'aucun de ses côtés n'a **tous** ses ennemis atteignables sans passer par elle (sinon erreur « porte jaune qui ne s'ouvre jamais ») ; depuis l'arrivée de chaque trou, un chemin de retour jusqu'au départ **sans aucune clé en main** (sinon erreur) ; roi scorpion et objets `sol` atteignables (erreur) ; grande clé posée au sol derrière une porte noire = erreur (même règle qu'au palais 1). Cas de test : `tools/test_level.py` (niveau d'essai du palais 2 écrit dans un dossier temporaire, 12 cas).
- Brouillon de la carte : `data/brouillon-palais-2/` (copie de `tools/carte-p2/etage-1.txt`, `etage-m1.txt`, `objets.txt`). Ce nom n'est **pas** ramassé par `build.py` (`data/palais-*`) : il ne va pas dans le jeu. Le renommer `data/palais-2/` (à la place de la salle de test) quand Diego aura répondu et que le jeu gérera ces éléments.

## Palais 2 : plusieurs palais et plusieurs héros (proposition, non validée)

Proposition de l'architecte (19/12/2026), à valider par Diego. Décisions de jeu : `docs/GAME_DESIGN.md` section 10. Les numéros de ligne renvoient à `src/game.template.html` à cette date.

### Fait (20/12/2026) : étapes 1 et 2
Builder. Palais 1 inchangé pour Bonnet-Vert, sauf le plafond de vie (20 cœurs, décision de Diego). Les numéros de ligne de la proposition ci-dessous sont périmés.
- **Étape 1, plusieurs palais** : `tools/build.py` sans argument construit tous les `data/palais-*/` (clé = numéro après `palais-`, check_level sur chacun, le palais 1 est obligatoire) et injecte `const LEVELS={"1":{…},"2":{…}}` à la place de `__LEVELS__` (l'ancien marqueur `__LEVEL__` n'existe plus). Avec des arguments (`python3 tools/build.py data/level-v1.json`), ces niveaux seuls, numérotés 1, 2… En tête du script : `PALAIS` = `?palais=` s'il existe dans `LEVELS`, sinon `'1'` ; `LV=LEVELS[PALAIS]` ; le reste du code est inchangé. Pas encore d'écran de choix (étape 7) ni de lien. « REJOUER » (`location.reload()`) garde le palais. Le service worker sert `./?palais=2` hors ligne comme `./` (`ignoreSearch`).
- `data/palais-2/` : **salle de test provisoire** (un étage RC 16 × 9 : départ, entrée E, coffre `coeur-entier`, 3 pots, une fourmi2), à remplacer par la transcription de la carte (P2.4). Pas de ligne `fin` : la salle ne se termine pas.
- **Étape 2, fiche héros** : `HEROES` (en tête du script, après `LV`) avec `bonnet-vert` = `{nom, art:'hero', hp:12, maxHp:40, vit:92, vitBottes:118, arme:'epee', bouclier:true, objets:['bomb','arc','eclat'], inv:{coin:401,bomb:8}}` ; `HERO` = `?heros=` s'il existe, sinon Bonnet-Vert ; `HART=ART[HERO.art]` remplace `ART.hero` (dessin, éclair de dégât, pieds, scènes titre/fin, carte). `ARMES.epee={press(p),update(p,dt)}` reprend tel quel le code de l'épée (`attackReq` → `press`, `swordHits()` déplacée à côté). `player.hp/max` ← `HERO.hp` ; `inv` = valeurs par défaut + `HERO.inv` ; `itemList()` filtre `HERO.objets` ; vitesse ← `HERO.vit/vitBottes` ; `hurt()` ne bloque au bouclier que si `HERO.bouclier` ; `give()` plafonne à `HERO.maxHp`.
- **Plafond 20 cœurs** (40 demi-cœurs) : au-delà de 10 cœurs, `updateHearts()` pose la classe `many` sur `#hud` : la colonne de gauche prend la place libre et les cœurs vont par rangées de 10 au plus (sur un téléphone 390 px : 8 par rangée en densité 3, 7 par rangée, donc 3 rangées, en densité 2), sans passer sous les étiquettes de droite. Jusqu'à 10 cœurs, rien ne change.
- Outils : `tools/shot.py --query "palais=2" --eval "…JS…"` ; `__palaisTest.state()` donne aussi `max`, `palais`, `heros`, `palaisList`.
- Reste visible du palais 1 dans le palais 2 : textes d'étage (`FLOORNAME` : « Rez-de-chaussée : le hall. »), titre, mort, fin (objet `TXT` par palais prévu plus haut).

### Fait (20/12/2026) : étapes 3 et 4
Builder. Bonnet-Vert inchangé (l'épée reste à l'appui, vérifié par `tools/test_input.py`, section 8).
- **Étape 3, bouton tenu** : la couche `input` gagne `input.fireRaw()` (bouton d'attaque tenu physiquement : `#atk` au doigt via `input.touchFire`, bouton du bas (0) de la manette via `input.padFire` lu dans `input.poll`, Espace/J/X/Entrée via `keys`) et `input.fireHeld()` = tenu **et** pas verrouillé. Verrou `fireLock` : posé par `frame()` à chaque image hors du mode play (menu, pause, carte, mort, titre), levé par `update()` dès que le bouton n'est plus tenu ; un bouton gardé enfoncé en fermant un menu ne compte donc pas avant d'être relâché. Hors du mode play, la charge en cours est annulée sans tir. `blur` de la fenêtre relâche toutes les touches (sinon une touche « collée » chargerait sans fin). Le front `attackReq` ne change pas.
- **Étape 4, L-1 jouable** : `HEROES['l-1']` = `{nom:'L-1', art:'l1', hp:20, maxHp:40, arme:'canon', bouclier:false, objets:['bomb','eclat'], inv:{coin:401,bomb:8}}` (choix par `?heros=l-1`, l'écran de choix reste l'étape 7). `ARMES.canon` : `press` tire une petite boule (`k:'boule'`, 1 dégât, 300 px/s, 0,9 s, 3 à l'écran au plus, cadence 0,15 s) et commence la charge `player.chg` ; `update` fait monter la charge tant que `input.fireHeld()`, et au relâchement tire la boule chargée si la charge est pleine (`k:'bouleC'`, 3 dégâts, 260 px/s, 1,1 s, `pierce` : traverse les fourmis, une touche par fourmi via `s.hit`, s'arrête sur les boss, murs, blocs, tourelles, orbes, pots, coffres). Avec `inv.capsule` (contenu `capsule-docteur-l`), 3 boules chargées en éventail (−20°, 0, +20°). Réglages dans la constante `CANON` (`cd, max, vit, vie, min, full, vitC, vieC, dmgC, eventail`) : retour visuel à partir de 0,3 s (le robot clignote vert, étincelles, petit son qui monte), charge pleine à 1 s (clignote plus vite, bip). Les tirs ont maintenant une demi-taille `r` (5 par défaut, comme avant). Tir dans les 4 directions = `player.dir`.
- Sprites **PROVISOIRES** (builder, d'après `docs/palais-2/heros-robot.jpg`) dans `src/sprites.js` : `ART.l1` (stand, walk, shoot, hold, hurt, dead), `ART.l1Ball.small/big` (boules vertes), `ART.item.capsule`. `heroPose()` montre `shoot[dir]` 0,15 s après un tir ; la charge teinte l'image du héros (`tint()`, cache par image).
- HUD : L-1 n'a pas l'arc (filtré par `HERO.objets`) ; le gros bouton s'appelle « TIR », l'aide manette « Tir », l'aide clavier « Espace : tir (tenir pour charger) ». `give('arc')` avec L-1 : message adapté (l'arc est gardé dans l'inventaire mais pas utilisable).
- **Coffres de L-1** (correction après relecture, Diego 20/12/2026, réponse B) : un héros avec `ouvreAuContact:true` dans sa fiche (L-1) ouvre un coffre en marchant contre lui `PUSHT` (0,3 s), aligné, dans la direction du regard, même logique que la poussée des blocs verts (`p.chestC/p.chestT` dans `update()`). Les boules n'ouvrent pas les coffres (elles s'arrêtent dessus). Bonnet-Vert n'a pas la propriété : il ouvre toujours à l'épée, marcher contre ne fait rien. `give('arc')` pour un héros sans arc : message seulement, ni arc ni flèches dans l'inventaire.
- Sauvegarde : une clé par palais **et par héros** autre que Bonnet-Vert (`palais-sauvegarde:<palais>:l-1`) ; celle de Bonnet-Vert ne change pas. `inv.capsule` est sauvegardé avec l'inventaire.
- `data/palais-2/` (toujours PROVISOIRE) : un 2e coffre en 13,4 avec `capsule-docteur-l` (place à valider par Diego), deux fourmis de test (10,3 fourmi2 et 10,5 fourmi3). `tools/level_v2.py` accepte le contenu `capsule-docteur-l`.
- Outils : `tools/shot.py` gagne `--pre-eval` (JS avant les touches), `"Espace+"` (touche gardée jusqu'à la capture) et `"wait*N"` ; `__palaisTest` donne `arme, fireRaw, fireHeld, fireLock, chg, capsule, arc, arrow, chests, dir, shots, ants` et `clearAnts()`.

### Fait (20/12/2026) : étapes 5 et 6
Builder. Palais 1 inchangé (mêmes fourmis, reine, roi, textes ; `tools/test_input.py` sections 1-7).
- **Étape 6, la carte** : `data/palais-2/` = copie du brouillon `data/brouillon-palais-2/` + réponses de Diego (`docs/palais-2/TRANSCRIPTION.md`) : porte noire `-1 19,12` devant la salle du roi ; les 7 portes noires « contre un mur » sont posées **dans** le mur, la cachette d'une case juste derrière (`1 51,26→52,26`, `1 51,28→52,28`, `1 39,29→39,28`, `-1 1,38→1,39`, `-1 13,38→13,39`, `-1 23,38→23,39`, `-1 23,29→23,30`), avec un trésor posé au sol (`sol`) : capsule du Docteur L en `1 52,26`, cœur entier, bombes, cœur, pièce ; hauteur passée de 39 à 41 lignes (cachettes du mur du bas) ; trou réduit à 2x2 (`49-50,16-17`, Diego : « gros carré noir 2x2 »), `lien trou 1 49,16 -> -1 40,22`. `data/palais-2/` est maintenant la référence (pas `tools/carte-p2/master.txt`). `check_level` : 0 erreur, 0 avertissement ; les deux portes jaunes listent les 10 mêmes scorpions du sous-sol.
- **Salle de test** : l'ancienne salle provisoire est dans `data/essai-p2/`, construite dans le même HTML sous la clé `"essai"` (`?palais=essai`, id `essai-p2`) pour `tools/test_input.py` (section 8). Un futur écran de choix des palais doit l'ignorer (id qui commence par `essai`).
- **Décor par palais** : `DECOS[LV.id]` (juste après `ART` dans le modèle) : sols `floor` (`1`→`ART.floor.w`, `-1`→`ART.floor.m`), murs `wall` (`ART.wall2`, via `WALLS`), noms d'étage `names` (« Étage 1 : le monde méchant. », « Sous-sol : le terrier des scorpions. »), couleurs de carte `mapCol`, textes `titre`, `mort`, `bijou`, `fin` (« Bravo ! » + « 2 bijoux sur 3 »). Sans entrée : le palais 1 tel quel. `AMB` gagne `w`/`m`.
- **Ennemis** : `ANTK` reçoit `scorpion-vert` (3 PV, 58 px/s, poursuit et pince) et `scorpion-rose` (3 PV, `crache`) avec `art` (sprites `ART.scorpionVert/Rose`, pose `attack` près du héros / en crachant) ; même butin que les fourmis, même `a.o`/`deadA`. Rose : `SPIT={near:3,far:5,cd:2,vit:130,vie:2.6}` : recule sous 3 cases, approche au-delà de 5, tourne autour entre les deux, crache une goutte (`lasers`, `k:'poison'`, sprite `ART.poison`, 1 cœur, le bouclier de Bonnet-Vert la pare) toutes les 2 s s'il voit le héros.
- **Boss** : table `BOSSK` (`reine`, `roi`, `roi-scorpion`) + `newBoss()` ; `b.type` = nom de `objets.txt` (fin : `LV.fin.boss===b.type`), `b.kind` = `q`/`k`/`z` (sauvegarde, dessin), `ext()` = état du comportement (remis par `resetBosses()` après une mort du héros). Paroles dans `BOSSTALK`. Roi scorpion : 50 PV, `ZSC={tailWind:.5,fan:.32,dropSp:140,chargeWind:.6,chargeSp:230,chargeMax:1.6,rest:.6}` : marche vers le héros (s'arrête à 2,2 cases), puis une fois sur deux **queue** (dard levé 0,5 s, 3 gouttes de poison en éventail ±18°) ou **pinces** (annonce 0,6 s en clignotant, il vise, puis fonce en ligne droite à 230 px/s jusqu'au mur ou 1,6 s) ; contact = 1 cœur. Vaincu : cœur entier (`objets.txt`) + bijou → même fin que le roi fourmi. Musique : l'air de la reine (non modifié).
- **Dégâts** dans `CANON` : `dmg:1` (petite boule), `dmgC:3` (chargée), `dmgE:2` (chaque boule de l'éventail, délégation). Aura de charge `ART.l1Charge` posée sur la bouche du canon (`CHARGE_AT` par direction) à la place de la teinte verte.
- **Terrain** : `^` pièges (`PIEGE={cycle:1.5,…}`, tous au même rythme : rentrés 0,75 s, à moitié, sortis 0,55 s ; sortis sous le héros = 1 cœur, sans bouclier ; sprite `ART.piege` animé dans `draw()`). `j` porte jaune fermée (solide), `J` ouverte : `updJaunes()` ouvre une porte dès que tous les ennemis d'une de ses listes `LV.jaunes[].salles` sont vaincus (`deadA`, ou boss mort) ; message « Une porte jaune s'ouvre ! » ; recalculée au chargement d'une sauvegarde. `D` trou : `TROUS` (pas dans `LINKS`), marcher dessus = chute de 0,5 s (le héros rapetisse en tournant, rien ne bouge), puis `goFloor(vers,'D')`, sans dégâts ; sprite `ART.trou` 64 x 64 sur la case en haut à gauche du bloc. Les arrivées des trous sont des points de départ du calcul des cachettes (`hidden`). Les pièges font partie des salles (`room`).
- **Objets au sol** (`sol`) : posés dans `drops` (`keep`, `sol`), ramassés au contact ; la sauvegarde garde ceux qui restent (les `sol` d'origine sont retirés avant de remettre ceux de la sauvegarde).
- Carte : porte jaune fermée en jaune, trou en noir. Tests : `tools/test_input.py` section 9 ; `__palaisTest` gagne `tile`, `killAll(f, garder)`, `hitZ`, `heal` et, dans `state()`, `lasers`, `trap`, `fallT`, `zboss`, `drops`, `ants[].k/o`.

### Fait (20/12/2026) : étape 7
Builder. Choix A pris par délégation (GAME_DESIGN.md section 10). Palais 1 inchangé en jeu (6 cœurs, pas d'essais, mêmes sauvegardes).
- **Écran de choix** : `CHOIX` = la page n'a ni `?palais=` ni `?heros=`. Alors l'écran titre propose JOUER (aucune sauvegarde) ou CONTINUER + NOUVELLE PARTIE ; JOUER et NOUVELLE PARTIE ouvrent `showChoixPalais()` (palais de `PALAIS_JEU` = clés de `LEVELS` sauf la salle d'essai, nom `DECOS[id].nom`, bijou allumé si gagné), puis `showChoixHeros(p)` (sprite `ART[art].stand.d`, `HEROES[h].capa`), RETOUR à chaque écran. Les boutons passent par `showCard` (classe `choix`) : doigt, manette, clavier comme les autres menus. Le choix appelle `goCouple(p,h,'jouer')` = `location.replace('?palais=p&heros=h&go=jouer')`. Au chargement, `boot()` retire `go` de l'URL (`history.replaceState`) puis : `go=jouer` → partie tout de suite si ce couple n'a pas de sauvegarde, sinon son écran titre (CONTINUER / NOUVELLE PARTIE, logique de sauvegarde inchangée) ; `go=suite` → `continueGame`. Une URL directe garde l'ancien titre (JOUER part sans choix) plus un bouton AUTRE PALAIS qui ouvre le choix. Limite : après le rechargement, Chrome ne garde pas le geste de l'utilisateur, le son démarre au premier toucher/touche suivant.
- **CONTINUER sans paramètre** : `titleCouple()` = le dernier couple joué (`palais-progres.dernier`, écrit par `startPlay`) s'il a une sauvegarde, sinon le couple de la page (palais 1, Bonnet-Vert) ; si ce n'est pas le couple de la page, rechargement avec `go=suite`. `readSaveOf(p,h)` lit la sauvegarde d'un autre couple avec les mêmes contrôles (`readSaveAt`).
- **Essais** : `DECOS['palais-2'].essais=10` → `ESSAIS`, `essais`. `#essais` sous les cœurs (« Essais : 10 », masqué sans essais, PROVISOIRE). `die()` enlève un essai et sauvegarde ; à 0 : `saveOn=false`, `clearSave()`, carte « Plus d'essais ! » / RECOMMENCER → `goCouple(…,'jouer')` (partie neuve). Sauvegarde : champ `essais` (seulement dans un palais à essais), relu borné à 1..ESSAIS.
- **Cœurs de départ** : `DECOS['palais-2'].coeursDepart=10` → `HP0` (demi-cœurs, borné à `HERO.maxHp`) pour `player.hp/max` et le minimum de `applySave` ; sans valeur, `HERO.hp` (Bonnet-Vert : 6 cœurs au palais 1).
- **Bijoux** : `localStorage['palais-progres']={v:1, finis:{"1":["bonnet-vert"],"2":["l-1"]}, dernier:{palais,heros}}`, écrit par `finish()` et `win()` (`markFini`). `nbBijoux()` = palais avec `LV.fin` finis d'après `finis` **ou** une sauvegarde `fin:true` (parties finies avant cette clé : rien à migrer). Écran de fin : `DECO.finTitre` (« Bravo ! ») + `DECO.fin` (« Le roi scorpion est vaincu », vide au palais 1) + `bijouxTxt(n)` (« 1 bijou sur 3. Deux palais t'attendent encore… », « 2 bijoux sur 3. Un dernier palais t'attend encore… »). `DECOS['palais-1']` existe maintenant (nom, textes de fin).
- **Porte violette (correction après relecture des étapes 5-6)** : avec `DECOS['palais-2'].violetVide`, une porte violette ne se referme derrière le héros que si la salle où il entre a encore un ennemi vivant (`roomHasEnemies(rid,f)` : fourmi/scorpion par sa case ou sa case de départ, boss pas vaincu). Corrige l'enfermement en 1 45,21 (entre la porte violette 45,20 et la porte noire 45,22). Palais 1 inchangé (pas de `violetVide`) ; 6 de ses portes donnent sur une salle sans ennemi (`__palaisTest.violets()`), question pour Diego dans GAME_DESIGN §10.
- **Points de sauvegarde du palais 2** (choix A par délégation) : `sauvegarde -1 40,23` (sous l'arrivée du trou) et `sauvegarde -1 18,12` (couloir avant la porte noire du roi scorpion) ; `check_level` : 0 erreur.
- Tests : `tools/test_input.py` section 9 (porte violette : palais 2 ressortir de 45,21, palais 1 la porte de la reine se referme toujours) et section 10 ; les autres sections ouvrent `?palais=1` (URL directe) par défaut. `__palaisTest` : `state().essais/bijoux/choix/titleView`, `setEssais(n)`.

### État actuel (ce qui est codé en dur)
- Un seul niveau : `const LV=__LEVEL__` (l. 170) ; `FL` (étages, l. 174), `setup()` (l. 349) et tous les globaux sont construits au chargement à partir de `LV`. `tools/build.py` n'injecte qu'un niveau (`DEFAULT="data/palais-1"`).
- Le héros est Bonnet-Vert partout : `player` (l. 284, `hp:12,max:12` = 6 cœurs, `HEART=2` l. 341), `inv` (l. 290), `itemList()` (l. 293), épée (`attackReq` l. 726, `swordHits` l. 831), bouclier frontal dans `hurt()` (l. 523-528), vitesse 92/118 bottes (l. 721), `useItem()` (l. 504), dessin `heroPose()` (l. 1038, `ART.hero`), `FOOT.hero` (l. 276), `FL_W.hurt` (l. 248), textes titre/mort/fin (l. 1320, 1325, 1365). Plafond de vie 20 (= 10 cœurs) dans `give()` (l. 427-428).
- Ennemis : table `ANTK` (l. 342) + `newAnt()` (l. 347), déjà générique (hp, vitesse, taille, palette) ; boss reine/roi écrits en ligne dans `setup()` (l. 363-364), comportement dans `updBoss()` (l. 875) selon `kind`. La barre de boss existe (`#bossbar`, l. 148).
- Projectiles : `shots` (flèches, éclat) gérés l. 784-797 avec `dmg`, collisions murs/fourmis/boss/pots déjà écrites : les boules du robot s'y branchent.
- Entrées : seulement des **fronts** (`attackReq`, `useReq`) ; aucun état « bouton tenu » pour l'épée (tactile `#atk` l. 1525, manette `press(0)` dans `input.poll`, clavier l. 1502).
- Pas de sauvegarde de progression : `localStorage` ne garde que `palais-fx` (l. 939).

### 1. Plusieurs palais
- `data/palais-2/` au même format v2 (la carte du palais 2 semble n'avoir **qu'un étage** : seul `etage-rc.txt` + `objets.txt`, ce que le format accepte déjà).
- **Un seul HTML** contenant les deux niveaux : `build.py` construit `data/palais-*/` et injecte `const LEVELS={"1":{…},"2":{…}}` à la place de `__LEVELS__` ; check_level tourne sur chacun. Coût : quelques Ko par niveau (dist fait 185 Ko).
- Choix du palais : `const PALAIS=new URLSearchParams(location.search).get('palais')||'1'; const LV=LEVELS[PALAIS];` en tête. Le sélecteur (écran titre : « PALAIS 1 / PALAIS 2 ») **recharge la page** avec `?palais=2`. Ainsi tout le code qui s'initialise depuis `LV` au chargement reste tel quel : zéro risque de « réinitialisation incomplète » d'un palais à l'autre. Le service worker met `./?palais=2` en cache comme `./` (navigation vers la racine).
- Progression : `localStorage['palais-progres']={bijoux:["1"], capsule:false,…}` écrit par `win()` ; l'écran de fin calcule « N bijou(x) sur 3 » au lieu du texte fixe (l. 1365), et le titre coche les palais finis. Pas de sauvegarde en cours de palais (comme aujourd'hui).
- Ligne optionnelle dans `objets.txt` : `palais 2 "Le monde méchant"` (nom, textes titre/mort/fin) et `heros robot` (héros(s) permis). Les textes en dur (FLOORNAME l. 280, mort l. 1325, fin l. 1365) passent dans un petit objet `TXT` par palais.

### 2. Modèle de héros
Une table `HEROES` (dans le modèle, près de `ANTK`), le héros choisi devient `HERO` :
```
vert:  {nom:'Bonnet-Vert', art:'hero', hp:12, maxHp:20, vit:92, vitBottes:118, arme:'epee', bouclier:true,
        objets:['bomb','arc','eclat'], inv:{coin:401,bomb:8}, magie:true}
robot: {nom:'Robot', art:'robot', hp:20, maxHp:40, vit:92, arme:'canon', bouclier:false,
        objets:[], inv:{coin:0}, magie:false, tir:{…voir 3}}
```
- `player` (l. 284) lit `hp/max` dans `HERO` ; `inv` initialisé depuis `HERO.inv` ; `itemList()` filtre `HERO.objets` ; `give()` plafonne à `HERO.maxHp` (10 cœurs + morceaux pour le robot).
- Un **aiguillage par arme** remplace l'appel direct : `ARMES={epee:{press,update}, canon:{press,hold,release,update}}`. L. 726-727 devient `ARMES[HERO.arme].update(dt)` ; le code de l'épée y est déplacé **sans modification** (Bonnet-Vert identique).
- `hurt()` : le blocage au bouclier n'a lieu que si `HERO.bouclier`.
- Dessin : `heroPose()` choisit `ART[HERO.art]` ; le robot doit fournir les mêmes poses (`stand/walk/hurt/dead/hold` + `shoot[d]` à la place de `attack`). `FOOT`, `FL_W.hurt` et le portrait du HUD suivent `HERO.art`. Sprites : `src/sprites.js` (artiste).
- Robot sans objet : on masque `#slot`/`#cyc` et la jauge de magie (classe `no-items` sur `<body>`), le gros bouton s'appelle « TIR ».

### 3. Tir du robot (vue de dessus)
- Direction : `player.dir` (4 directions, comme l'arc) ; départ à 12 px devant le canon.
- **Petite boule** à l'appui : `shots.push({k:'boule', vitesse 300, life .9, dmg 1})`, au plus 3 à l'écran, cadence 0,15 s.
- **Charge** tant qu'on tient : 0-0,4 s rien ; 0,4-1,2 s niveau 1 (boule moyenne, 12 px, dmg 2) ; ≥ 1,2 s niveau 2 (grosse boule 20 px, dmg 3, traverse les petits ennemis). Tir **au relâchement**. Le robot clignote (2 couleurs selon le niveau) + son qui monte. On peut marcher en chargeant.
- **Boule composée** (après `capsule-docteur-l`, nouveau contenu de coffre) : charge pleine = 3 boules en éventail (−20°, 0, +20°), ou une boule qui éclate en 4 à l'impact (question A/B).
- Les boules utilisent la boucle `shots` existante (collisions, pots, orbe, tourelle) : il suffit d'un champ `pierce` et de tailles (`r`) au lieu des 5 px fixes.
- **Entrées** : nouvel état `fireHeld` dans la couche `input`, en plus du front `attackReq` :
  - tactile : `#atk` pointerdown → `fireHeld=true`, pointerup/cancel/leave → `false` (l. 1525-1527) ;
  - manette : bouton du **bas** (0) tenu = `b[0]` dans `input.poll` (même bouton que l'épée) ;
  - clavier : Espace/J/X tenus = `keys[…]` (déjà mis à jour par keydown/keyup).
  - Garde : un bouton déjà tenu à la fermeture d'un menu ne charge pas tant qu'il n'est pas relâché (comme `menuKey`). Le palais 1 n'utilise que le front : rien ne change pour lui. `tools/test_input.py` gagne un test « tenir 1,5 s puis relâcher ».

### 4. Ennemis génériques
- `ANTK` devient `ENNEMIS` (mêmes champs + `sprite`, `nom`) : `fourmi2/3/5` inchangés, `scorpion-vert` et `scorpion-rose` `{hp:3,…}`. `newAnt()` reste le constructeur, `hitAnt()`/`updAnt()` servent tels quels (déplacement de poursuite) ; dessin choisi par `sprite`.
- Boss : table `BOSSES={reine:{hp:9,…}, roi:{hp:10,…}, 'roi-scorpion':{hp:50, w, h, comportement}}` lue par `setup()` à la place des deux lignes 363-364 ; `updBoss()` aiguille sur `comportement`. La barre `#bossbar` affiche les 50 coups.
- Niveau : nouveaux caractères dans `level_v2.py` (`OBJ_CHARS`), par ex. `g` scorpion vert clair, `p` scorpion rose, `S` roi scorpion (bloc de taille donnée, la carte le dessine sur ~6 × 2 cases) ; `check_level.py` vérifie les blocs du roi comme ceux de la reine.

### 5. Étapes (le jeu reste jouable à chaque étape)
1. **build multi-palais** : `__LEVELS__`, `?palais=`, `data/palais-2/` minimal (une salle de test) ; palais 1 inchangé (test_input + capture identique).
2. **HEROES/ARMES** : Bonnet-Vert extrait, aucun changement visible (mêmes tests).
3. **`fireHeld`** dans `input` (3 appareils) + test automatique.
4. **Robot** jouable dans la salle de test : petite boule, charge, HUD (artiste : sprites, jauge).
5. **ENNEMIS/BOSSES** génériques + scorpions et roi scorpion.
6. Transcription de la carte du palais 2 (P2.4) + check_level.
7. Capsule du Docteur L et boule composée ; progression des bijoux.

Risques : taille du fichier unique (1 557 lignes, +400 estimées) → si besoin, un `src/heros.js` collé par `build.py` comme `sprites.js` (même HTML final ; seulement avec l'accord de Diego). Régressions du palais 1 → étapes 1-2 sans changement de comportement, vérifiées par `test_input.py`. Caractères de niveau en conflit (`.`/`y`/`o` de la v1) → choisir des lettres libres et les tester. Tactile : la charge demande de tenir le bouton pendant qu'on bouge le joystick (deux doigts : déjà le cas avec l'épée).
