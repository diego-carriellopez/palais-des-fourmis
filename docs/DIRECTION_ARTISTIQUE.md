# Direction artistique : Palais des fourmis

Document de l'`artiste`. Source : la légende de `docs/carte-v2.jpg` et le dessin du héros (`docs/interface-heros.jpg`). Les couleurs du jeu suivent les feutres des enfants : franches, lisibles, une couleur = un sens.

## 1. Sprites

- Tout est dessiné en code, au pixel, dans **`src/sprites.js`** (module `PalaisArt`, aucun fichier image, aucune bibliothèque). `PalaisArt.buildArt()` rend une fois, au chargement (~0,3 s), tous les sprites dans des canvas ; la liste des noms est en tête du fichier. `tools/build.py` colle le module dans le HTML du jeu (marqueur `/*__SPRITES__*/`) : le jeu reste un seul fichier sans réseau. Planche de démonstration : `art/prototype/style.html` (copie à jour dans `dist/aide/` à chaque construction).
- Style « 32 × 32 » validé par Diego : une case = **32 × 32 vrais pixels** (4 fois plus de détail que l'ancien 16 × 16 en gros pixels), ombrage par rampes de couleurs, lumière en haut à gauche, contour sélectif (clair côté lumière, sombre côté ombre).
- Bonnet-Vert : marche 4 images, coup d'épée 3 images en 64 × 64 centré (4 directions) + éclair de lame, bouclier levé quand il pare, objet brandi au-dessus de la tête ~1 s (clé, bijou, objet de coffre), touché (alterné avec une silhouette blanche), mort.
- Fourmis : 3 tailles (jeune plus petite, adulte plus grande), 4 directions, marche 0-1-2-1, éclair blanc quand on les touche.
- Boss (reine, roi) : 64 × 64 (2 × 2 cases), **debout, face au joueur**, couronne sur la tête ; images repos / respire / pond (reine) ou crache le feu (roi), éclair blanc touché. Un œuf apparaît quand la reine pond.
- Objets au sol et icônes : 16 × 16, posés au centre de la case, petit rebond ; la pièce tourne, la bombe crépite et clignote en blanc avant d'exploser ; explosion 6 images agrandie × 2 (le souffle fait ~46 px de rayon).
- Sols : 4 variantes par étage, choisies au hasard mais toujours pareil pour une case (hachage de x,y). Murs : « de face » si la case du dessous est du sol, sinon « dessus de mur » ; mousse rare (30 % des murs de face à l'étage -1, 5 % ailleurs). Portes : version « h » dans un mur horizontal (murs à gauche et à droite), sinon « v ». Tapis : début / bande / fin selon les cases de tapis voisines.
- Ajouts dans le jeu par rapport au module : icône de l'éclat magique (étoile cyan), passage secret dans un « dessus de mur » (fissure fine dessinée sur le dessus), portrait du boss dans la bulle (haut du sprite 64 × 64).

### Reine et roi : deux silhouettes d'après de vraies fourmis (19/12/2026)

Diego trouvait la reine et le roi trop pareils. Les deux sont redessinés d'après l'anatomie d'une vraie fourmi (connaissances générales d'entomologie, aucune photo ni sprite copié ou décalqué, aucun fichier externe) : tête avec **antennes coudées** (long premier article, coude, petite massue au bout) et **mandibules**, **thorax** où s'attachent les **6 pattes articulées** (hanche, genou, pied fin plus sombre), **pétiole** (le petit nœud de la « taille »), **gastre** (le ventre). Comparaison : `/aide/reine-roi.png`.

| | Reine | Roi |
|---|---|---|
| Idée réelle | Une vraie reine a un gastre énorme, gonflé d'œufs, où la peau claire apparaît entre les anneaux ; elle perd ses ailes après son vol nuptial (il ne reste que deux cicatrices sur le thorax) et bouge peu | Le roi n'existe pas chez les vraies fourmis : on garde le dessin de Diego (orange et rouge, couronne, feu) et on l'habille en roi |
| Silhouette | Ronde et large : petite tête, **pas d'ailes**, thorax un peu plus large, gastre très gros (encore agrandi pour compenser la largeur des ailes), pattes courtes | En trapèze : grosse tête carrée, grandes mandibules en faucille, cape qui s'évase jusqu'au sol, gastre plus mince |
| Couleur dominante | Rouge rosé `antQ` (`#d63f5c`) rayé de crème `qMem` (`#f0c0a0` / `#ffe2c8`) ; deux **cicatrices d'ailes** dorées `gold` (3 × 3 pixels cerclés de rose sombre) sur le thorax | Orange `antO` (`#d0561c`) pour la tête et les pattes, ventre rouge `kingR` (`#b02828`), **plastron noir `plast` bordé d'or** avec un bijou, **cape violette** `viol` (`#4c2272` / `#6a34a0`) à ourlet doré |
| Visage | Yeux ronds doux, cils, joues roses, sourire | Yeux plissés, gros sourcils noirs en V, mandibules à pointes noires |
| Couronne | Petit diadème (3 pointes) | Grande couronne (5 pointes, 5 pierres) |
| Animation | 0 repos, 1 respire (le gastre gonfle), 2 pond (œuf en bas du ventre) | 0 repos, 1 respire (poings levés), 2 crache (mandibules grandes ouvertes, feu) |

**Choix de Diego (19/12/2026, choix B)** : la reine n'a plus d'ailes, comme une vraie reine après son vol nuptial ; il ne lui reste que les deux cicatrices dorées sur le thorax. Sa signature est désormais le gros gastre rayé rose-rouge et crème. La couleur `qWing` est supprimée. Comparaison avec ailes / sans ailes : `/aide/reine-roi.png`.

Règle : à n'importe quelle taille, la reine se lit « grosse boule rayée rose et crème », le roi « orange sur une cape violette ». Noms des sprites, taille 64 × 64, position et éclair blanc inchangés.

### Rendu à l'écran

- Canvas net en haute densité : `GP` = nombre **entier** de pixels physiques par pixel du jeu (`devicePixelRatio` × `ZOOM`, arrondi), sans lissage. Le canvas est peint à la résolution du jeu (`PXMAX=1` : un pixel du canvas = un pixel du jeu) puis agrandi × `GP` par le navigateur (`image-rendering:pixelated`) : même netteté, 4 à 9 fois moins de pixels à peindre (téléphone dpr 3 : 28 → 60 images/s ; 1200 × 800 dpr 2 : 19 → 60 images/s sur le Pi). La caméra avance d'un pixel du jeu à la fois.
- `<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">` est indispensable (sans lui, Chrome Android met la page à 980 px).
- Une case = 32 px CSS × `ZOOM`, `ZOOM` entier : **1 sur téléphone**, **2 sur tablette** (dès que 14 × 10 cases de 64 px tiennent, ex. 1200 × 800 : 18 × 12 cases visibles). Avec 32 px partout, la tablette montrait presque tout l'étage (37 × 25 cases) et le héros faisait 32 px : trop petit pour un enfant. `ZOOM_MAX=1` dans le code remet 32 px partout.
- La caméra garde le héros au milieu de la zone libre (entre le HUD et les commandes) et ne s'éloigne pas du plan de l'étage.
- La carte fixe de l'étage (sols, murs, portes, tapis, escaliers, échelles, plaques des blocs bleus, gravats) est pré-rendue dans un canvas, refait seulement quand une case change (porte ouverte, mur cassé, changement d'étage).

### Effets « au-delà de la SNES » (légers)

- Ombres portées douces (ellipse floue) sous tout ce qui est posé au sol ; sans effets : ombre plate à 25 %.
- Ombre d'ambiance par étage (obscurité violette trouée par les lumières) : -1 nettement plus sombre (56 %), RC 20 %, étage 1 14 %, étage 2 10 %. Lumières : le héros (plus forte à l'étage -1), escaliers roses, orbes (orange ou bleu selon l'état), tourelles (plus fort quand elles chargent), portes violettes, potions, rayons, boules de feu, éclats magiques, explosions, roi qui gonfle. Halos colorés additifs autour des lumières vives. Pas de torches : le plan n'en a pas (le module en a, prêtes si Diego en dessine).
- Vignettage léger (bords assombris), compté dans la même carte d'obscurité.
- Reflets sur les grandes dalles de l'étage 2 (héros, roi), seulement si le sol continue sous leurs pieds.
- Ombre douce au pied des murs (dans la carte pré-rendue).
- Interrupteur « Effets » : touche **F** ou bouton dans le HUD ; le choix manuel est mémorisé (`localStorage`, clé `palais-fx`) et désactive la coupure automatique pour la session. Coupure automatique (avec un message, non mémorisée) si le jeu reste sous ~45 images/s pendant 3 s.
- Coût mesuré (19/12/2026, Pi, Chromium headless sans carte graphique, salle des fourmis du RC) : 390 × 780 : 60 images/s avec ou sans effets (dessin 3,8 ms / 0,5 ms) ; 1200 × 800 : ~50 images/s avec effets (dessin 2,7 ms, le reste est le compositing logiciel), 60 sans. La carte d'obscurité est à mi-résolution, posée en une seule passe normale sans lissage (marches de 2 pixels, dans l'esprit pixel art) : `multiply` et le lissage coûtaient deux fois plus cher.

## 2. Palette par élément (légende de la carte v2)

| Élément | Caractère / objet | Couleur sur la carte | Couleurs dans le jeu |
|---|---|---|---|
| Mur | `#` | gris | rampe `wall` de `#202228` à `#c8ccd4` (base `#80858f`) ; mur de face en briques, dessus de mur en pierres |
| Passage secret (s'ouvre avec une bombe) | `s` | signes « < < » et « ⌟ » | mur gris normal + fine fissure en zigzag `#33363d` / `#b4b9c2` |
| Sol étage -1 | `PAL.d` | marron foncé | `#6e3c20` |
| Sol RC | `PAL.o` | marron-orange | `#c8662b` |
| Sol étage 1 | `PAL.y` | jaune | `#efb21c` |
| Sol étage 2 | `PAL.l` | orange clair | `#f6b886` (pêche), grandes dalles |
| Tapis | `t` | jaune-vert clair | `#d9ea7a`, franges `#f2f8c0` |
| Escalier en colimaçon | `@` | rose | `#ee91b6` / `#ffc2da`, animé |
| Échelle | `H` | violet clair | montants `#c9a8ec`, trou sombre `#1a1324` |
| Porte qui se referme | `v` / `Z` | violet | `#4c2272`, liseré `#b45cf0` |
| Porte à petite clé | `r` | rouge + trait noir | `#b82a2a`, montants dorés |
| Porte à grande clé | `n` | rouge + gros pavé noir (décision de Diego du 19/12, `/aide/porte-roi.jpg`) | porte rouge `#b82a2a`, gros pavé noir massif au centre (rampe `plast`), liseré doré, grande serrure dorée `#f2c230` |
| Entrée du palais | `E` | noir (« entrée ») | seuil `#050407`, marche de pierre grise |
| Bloc qu'on peut bouger | `G` / `bloc` | vert (plus clair) | `#5fc24a`, pierre taillée |
| Tourelle | `T` / `tourelle` | vert foncé | socle `#14392b`, œil rouge |
| Blocs qui sortent du sol | `b` | bleu | `#3f6fd6` |
| Point de sauvegarde | ligne `sauvegarde` d'`objets.txt` + l'entrée | (pas sur la carte ; choix A + C de Diego) | sceau rond posé au sol : biseau de pierre grise, anneau doré, ardoise bleu-vert `#1d4450`, 4 runes et gemme en losange cyan `#6fe4f4` ; **allumé** = point de reprise actuel, **éteint** (gemme et runes bleu-gris, anneau terne) = l'autre point ; lueur cyan qui pulse avec les effets (`/aide/point-sauvegarde.png`) |
| Orbe (« pokéball ») | `O` / `orbe` | orange et bleu, trait noir | boule orange et bleue : orange en haut = blocs sortis, bleu en haut = rentrés |
| Coffre | `C` / `coffre` | bleu et orange | `#2a4fa8` / `#6cc8f5`, fermoir doré |
| Pot | `P` / `pot` | marron, point noir | `#b0683a` |
| Jeune fourmi | `fourmi2`, `ANT.g` | vert clair | `#66bd45` |
| Fourmi ado | `fourmi3`, `ANT.r` | rouge | `#d8302a` (plus vif que le roi) |
| Fourmi adulte | `fourmi5`, `ANT.o` | orange | `#d0561c` |
| Reine | `ANT.q` | gros carré rouge | `#d63f5c` rayé de crème `#ffe2c8`, ailes blanches, petit diadème |
| Roi | `ANT.k` | orange et rouge | tête `#d0561c`, ventre `#b02828`, plastron noir bordé d'or, cape violette `#4c2272`, grande couronne |
| Potion de magie | `M` / `potion`, icône `magie` | goutte verte | `#4be06a` (le vert de la barre de magie) |
| Petite clé | icône `cle` | clé jaune | `#f2c230` |
| Grande clé | icône `gcle` | clé jaune, tête noire | tige `#f2c230`, tête `#111` |
| Bijou | icône `bijou` | rouge (légende « BIJOU ») | pierre `#e0302a` sur anneau doré |
| Cœur | icône `heart` | rouge | `#e23b3b` |
| Flèche | icône `fleche` | flèche orange | pointe grise, empennage rouge |

Règles de couleur :
- **Ce qui fait mal** est rouge-orange vif (lasers `#ff4a1a`, fourmis, boss). **Ce qui se ramasse** flotte et brille (petit rebond). **Ce qui s'ouvre** porte de l'or (fermoir, cadenas, montants de porte).
- Une porte se lit à sa couleur : rouge à trait noir fin = petite clé, rouge à **gros pavé noir** (liseré et grande serrure dorés) = grande clé, violette = se referme derrière toi.
- Vert foncé (tourelle) et vert clair (bloc à pousser) doivent rester très différents : la tourelle a un socle presque noir et un œil, le bloc est une pierre vert vif sans œil.
- Le passage secret doit rester **presque** un mur : seule la fissure le trahit, pour récompenser l'enfant qui regarde bien.

## 3. Interface

- **HUD en haut** : cœurs en haut à gauche (sprites plein / demi / vide), en dessous la barre de magie verte avec la potion, puis les compteurs (pièces, bombes, flèches, clés…). En haut à droite : l'étage courant, l'état des blocs bleus, le bouton « Effets », puis côte à côte le bouton Son (haut-parleur) et « Pause », et la mini-carte.
- Les icônes du HUD sont les sprites 16 × 16 du module, transformés en images au chargement et agrandis d'un nombre entier de pixels physiques (variable CSS `--ic`).
- Barre du boss : posée juste sous le HUD (elle ne chevauche plus l'étiquette d'étage sur téléphone).
- Bulle des boss : cadre doré, portrait du boss, nom en or, réplique en police pixel ; au-dessus des commandes, le jeu continue.
- Écran titre et écran de fin : une petite scène en sprites (192 × 56 pixels, agrandie d'un nombre entier de fois) en haut de la carte.
- Valeurs de départ du dessin de l.enfant : 21 flèches, 8 bombes, 401 pièces.
- Un compteur n'apparaît que quand il sert (clés, grande clé, bijou, morceaux de cœur, bottes).
- **Objet sélectionné** : carré à bord orange (comme sur le dessin), en bas à droite, à côté du bouton épée.
- Police pixel (`Press Start 2P`) pour les titres, compteurs et boutons ; police système (Roboto sur Android) pour les phrases. La police pixel (licence OFL, `src/fonts/`) est intégrée au HTML par `tools/build.py` : aucune requête réseau.
- Le « É » majuscule manque dans la police pixel : dans les textes en police pixel (bouton ÉPÉE, étiquette d'étage, messages, bulle, sous-titre), on écrit un E et on dessine l'accent en CSS (`<span class="ea">E</span>`, fonction `pxT()` pour les textes du jeu).
- Textes : phrases de 12 mots maximum, vocabulaire d'enfant, une idée par phrase. Les messages (`toast`) restent 2 à 3 secondes.

## 4. Commandes tactiles (tablette Android tenue à deux mains)

- Joystick à gauche (128 px), bouton ÉPÉE rond à droite (92 px), bouton objet (64 px) à côté, petit bouton « changer d'objet » (30 px) sur son coin.
- Tout se joue au pouce : rien d'important au milieu de l'écran, cibles d'au moins 44 px, marges de sécurité (`safe-area`) respectées.
- L'écran titre doit tenir sans défiler sur un téléphone 390 × 780, bouton JOUER bien visible.

## 5. Clavier et manette

- Clavier : flèches ou ZQSD pour bouger, Espace épée, E objet, R changer d'objet, F effets, N son (ligne d'aide en bas de l'écran sur ordinateur).
- **Manette : on indique la POSITION du bouton, jamais sa lettre.** Les manettes 8BitDo inversent A et B (et X et Y) selon le mode : écrire « A » tromperait l'enfant une fois sur deux. On écrit donc « bouton du bas », « bouton de droite », « bouton de gauche », « bouton du haut », ou on dessine les quatre ronds en losange avec le bon rond rempli.
- Même règle pour les gâchettes : « gâchette gauche / droite », pas « L1 / LB ».
- L'aide affichée suit l'appareil utilisé en dernier (tactile, clavier ou manette).

## 6. Sons et musique (étape 7, choix C de Diego, 20/12/2026)

Tout est **synthétisé dans le code** (WebAudio, section « son et musique » de `src/game.template.html`) : aucun fichier de son, aucun réseau, aucun air repris ou imité d'un jeu existant. Aperçus à écouter sur la tablette : `/aide/sons.html` (WAV rendus par `tools/sons.py`).

**Règles** : sons **courts et doux** (enfants, haut-parleurs de tablette) : pas d'aigus perçants (passe-bas à 6,5 kHz sur tout, ondes filtrées, la plupart des bruitages sous 0,3 s), un **limiteur** (compresseur) en sortie pour qu'aucune explosion ne sature. Un son = un sens : ce qui se ramasse monte (notes vers l'aigu), ce qui fait mal descend, ce qui s'ouvre résonne.

**Instruments des bruitages** : onde « pulse » 25 % et 12,5 % arrondie (harmoniques aiguës atténuées), triangle, sinus, bruit filtré ; un peu de la réverbération de la musique pour les lier à elle.

| Moment | Bruitage (`snd('nom')`) |
|---|---|
| Coup d'épée | `swing` : souffle de bruit qui descend |
| Fourmi touchée / vaincue | `hit` (petit choc) / `kill` (3 notes qui tombent + bouffée) |
| Héros touché / mort | `hurt` (glissé vers le grave) / `death` (6 notes lentes qui descendent) |
| Bouclier qui pare | `parry` (petit « ting ») |
| Coffre | `chest` : arpège do-mi-sol-do puis une cloche |
| Clé, objet, bijou | `item` (deux notes qui montent) ; `bijou` (fanfare courte) |
| Cœur, pièce, potion | `heart` (sinus doux), `coin` (trois gouttes aiguës), `potion` (arpège qui monte) |
| Porte à clé qui s'ouvre / fermée | `door` (frottement + deux notes) / `locked` (deux coups sourds, une fois toutes les 2,5 s) |
| Bombe | `fuse` (mèche qui grésille) puis `boom` (grondement + souffle) ; passage secret : `secret` (petit arpège de découverte) |
| Flèche, éclat magique | `arrow` (sifflement), `beam` (glissé brillant) |
| Bloc poussé | `push` (raclement grave) |
| Escalier / échelle | `stairs` (arpège qui monte) / `ladder` (qui descend) |
| Point de sauvegarde | `save` : 4 notes de cloche (« Partie sauvegardée ») ; aussi au retour à l'entrée après le bijou |
| Boss | `boss` (grondement à son réveil), `talk` (petit babil pendant la bulle), `bossHit`, `bossDown` (explosion puis arpège) |
| Menus | `tick` (choisir, changer d'objet, onglet de carte), `ok` (valider), `pause` (deux notes qui descendent) |

Les autres petits sons (tourelle, boule de feu du roi, œuf de la reine, blocs bleus) restent des notes simples, passées par le même bus adouci.

**Musique** (refaite après les retours de Diego du 20/12/2026 : « plus calme », « plus Super Nintendo que NES », « le roi doit avoir son air ») : **ambiance des RPG d'action Super Nintendo** (sons ronds façon échantillons, écho, harmonies colorées), mais **compositions originales** : on s'inspire du style, **jamais** d'une mélodie, d'une suite d'accords ou d'un son d'un jeu existant.

- **Instruments** (synthétisés, `INS`) : flûte (onde douce, vibrato qui arrive après l'attaque, petit souffle), hautbois, célesta (cloche douce en modulation de fréquence), harpe, marimba, pizzicati, cordes et chœur (deux oscillateurs désaccordés filtrés, attaque lente), cors et cuivres (filtre qui s'ouvre), basse aux doigts ; batterie douce : grosse caisse feutrée, caisse claire feutrée, maracas, tambour grave, **timbales** (accordées sur l'accord). Aucune onde carrée nue dans la musique.
- **Écho et réverbération**, comme la puce son de la Super Nintendo : écho filtré (une croche, ~0,25 à 0,4 s, 3 répétitions qui s'assombrissent) sur la mélodie, le contre-chant et l'arpège ; réverbération de 2,2 s partagée, calculée une fois.
- **Écriture** : croches, boucles de **16 mesures** (36 à 60 s, moins répétitif) ; un accord par mesure, couleurs modales (lydien, dorien, mixolydien, éolien), accords à 7e, 9e, sus, basse pédale ; pistes : mélodie, contre-chant, nappe, arpège (en doubles croches), basse, batterie. Stéréo légère (arpège à droite, contre-chant à gauche).
- **Volume** : musique autour de −19 à −22 dBFS RMS (aperçus), crêtes sous 0,6 ; les bruitages passent au-dessus.

| Air | Quand | Tonalité, tempo | Instruments, caractère |
|---|---|---|---|
| Titre | écran titre | ré majeur (couleur lydienne), 72 | célesta sur cordes, harpe, contre-chant grave des cordes ; doux, sans batterie |
| Palais | RC | fa majeur, 86 | thème du palais : flûte, harpe, cordes, basse, maracas ; calme, aventureux |
| Palais (variante) | étage 1 | la majeur, 94 | même thème plus clair : célesta, contre-chant de flûte, marimba, chœur (le nid de la reine) |
| Palais (variante) | étage 2 | mi bémol majeur, 76 | même thème solennel : hautbois, cordes, cors, harpe lente, timbale (le trône) |
| Cave | étage −1 | ré dorien sur pédale, 64 | flûte grave, chœur, harpe rare, tambour lointain, beaucoup d'écho ; mystérieux, plus bas |
| Reine | reine réveillée | mi mineur (couleur phrygienne), 112 | cordes, pizzicati obstinés, chœur ; tendu sans être aigu |
| **Roi** | roi réveillé | do mineur éolien, 92 | **son air à lui** : cuivres, cordes graves, timbales, coups de harpe ; majestueux et lourd |
| Fin | écran de fin | do majeur, 96 | fanfare chaude de 6 mesures (cuivres, harpe, roulement de timbale), une seule fois |

Fondus enchaînés (~0,8 s) à chaque changement d'air (étage, boss réveillé ou vaincu, fin). **Pause et carte** : musique baissée à 30 %. **Mort** : la musique s'arrête, seul le son de mort joue. **Appli en arrière-plan** : silence complet.

**Réglage « Son »** : trois crans, **tout** → **sans musique** → **muet** → tout. Bouton au haut-parleur dans le HUD, à gauche de « Pause » (ondes + note dorée = tout ; ondes sans note = sans musique ; croix rouge = muet ; un message rappelle le cran choisi), touche **N**, et bouton **SON : …** dans la pause (atteint à la croix, validé au bouton du bas : un appui = un cran, on reste dans la pause). Le choix est mémorisé (`localStorage`, clé `palais-son`).

## 7. Lisibilité pour un enfant

- Un coup d'œil suffit : ce qui fait mal est rouge-orange, ce qui se ramasse brille et bouge, ce qui s'ouvre a de l'or.
- Chaque ennemi garde la couleur de la carte (vert, rouge, orange) : l'enfant reconnaît « sa » fourmi.
- Contrastes forts entre sol et objets ; pas de détail plus petit qu'un gros pixel.
- Toujours un retour : son, éclat de particules ou message court quand on frappe, ramasse ou ouvre.

## 8. Palais 2 : le monde méchant (artiste, 20/12/2026)

Sources : `docs/palais-2/heros-robot.jpg` (L-1) et `docs/palais-2/carte.jpg` (plan). Rien n'est copié d'un jeu existant : on suit le dessin de la famille. Planche : `/aide/style.html`, groupes « L-1 » et « Palais 2 » (capture : `shots/planche-palais2.png`).

**Ambiance** : un peu plus sombre et froid que le palais 1 (murs gris bleutés, joints sombres, fêlures, griffures), jamais effrayant pour un enfant : bêtes rondes aux grands yeux, couleurs franches de la carte.

### L-1, le robot du Docteur L

| Repère du dessin | Dans le sprite (32 × 32) |
|---|---|
| Casque pointu | **3 marches d'escalier** (2, 6, 10 pixels) au-dessus d'une tête carrée plus large, reflet clair sur le bord gauche de chaque marche |
| Grand visage orange | écran orange clair `#f7b765` cadré de bleu, reflet en haut, ombre en bas |
| Œil noir à pupille blanche, bouche noire | deux yeux 3 × 3 noirs à pupille blanche (de face), un seul tout devant (de profil, avec l'encoche bleue du dessin) ; bouche noire |
| Col bleu clair | col `l1L` + bande verticale (le « T » du dessin) + ceinture bleu clair à boucle verte |
| Main ouverte | pouce écarté et doigts séparés par des trous (de profil : doigts vers l'arrière, comme le dessin) |
| Bras-canon | **avant-bras étroit puis gros bloc-canon** plus large que la main, 2 anneaux bleu clair, **bouche ronde sombre qui luit en vert** ; de face il pend à droite, de dos à gauche, de profil il est tendu devant |
| Grosses bottes | bottes en escalier, semelle sombre |

Tirs : de face le canon se lève **vers toi** (on voit la bouche ronde et sa lueur verte), de dos il se lève **vers le haut** à côté du casque, de profil il crache une étincelle. Différent de Bonnet-Vert d'un coup d'œil : tout bleu, tête carrée orange, pas de bouclier. Boules : petite (10 × 10, cœur blanc), chargée (20 × 20, anneaux et 8 éclats). Charge : `ART.l1Charge` (facultatif, à poser sur la bouche du canon en plus de la teinte verte actuelle). Capsule du Docteur L : coffret blanc à bords bleus, poignée, gros « L » bleu et voyant vert.

### Ennemis, pièges, décor

| Élément | Couleur sur la carte | Dans le jeu |
|---|---|---|
| Petit scorpion vert clair (pince) | carré vert clair | `scV` `#7cd04e`, vu de dessus, queue en crochet sur le côté (silhouette lisible), grosses pinces, 8 pattes, grands yeux ; attaque = pinces grandes ouvertes en avant |
| Petit scorpion rose (crache) | carré rose | `scR` `#ee7ab4` ; attaque = dard plus levé, gueule ouverte avec une goutte violette |
| Poison | (pas sur la carte) | goutte **violette** `#c060e8` à bulles vertes : ni rouge (ce qui fait mal au palais 1 reste lisible), ni vert scorpion |
| Roi scorpion | grand scorpion noir | 64 × 64, face au joueur comme la reine et le roi : carapace **noire à reflets bleutés** (vernie), **couronne d'or**, yeux dorés aux sourcils en V, **pinces en « C »** comme sur la carte, grosse queue qui passe au-dessus de la tête, dard pointé vers le héros ; vaincu : yeux en croix, queue à terre, couronne tombée |
| Piège | croix de carrés noirs | plaque **noire** à 9 trous ; pics d'acier qui sortent (rentré / à moitié / sorti) |
| Porte qui s'ouvre seule | trait jaune | porte **jaune** `#f2c82a` à lattes, emblème de pince en creux ; mêmes états que la porte violette |
| Trou vers le sous-sol | gros carré noir 2 × 2 | rebord de pierre grise, marches qui s'enfoncent dans le noir |
| Sol de l'étage du haut | blanc | dalles pâles `#c6c3ce`, joints froids, fines fêlures (`ART.floor.w`) |
| Sol du sous-sol (terrier) | marron | terre tassée `#704220`, cailloux, petits trous de terrier, racine (`ART.floor.m`) ; différent des pierres de l'étage −1 du palais 1 |
| Murs | gris | pierre `wal2` plus froide et plus sombre que `wall`, fissures (`ART.wall2`) |

À brancher par le builder (noms exacts dans l'en-tête de `src/sprites.js`) : `FLOORKIND` → `w` / `m`, murs `ART.wall2` au palais 2, et les nouveaux sprites. À faire valider par Diego sur la tablette : L-1 face au dessin, le crochet de queue des petits scorpions, la goutte violette du poison.
