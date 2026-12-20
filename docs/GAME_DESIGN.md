# Cahier des charges : Palais des fourmis

Source : `docs/carte-v2.jpg` (plan et légende), `docs/interface-heros.jpg` (héros et interface), et ce que Diego a dit à l'oral. Quand une ligne est marquée **à confirmer**, la lecture du dessin n'est pas sûre.

## 1. Le jeu en bref

Le héros (bonnet vert, cheveux jaunes, tunique verte, bouclier bleu) explore un palais vu de dessus. Il avance dans des salles, combat des fourmis à l'épée, ramasse du butin, ouvre des coffres et des portes avec des clés, et finit par battre la reine et le roi fourmi.

## 2. Légende de la carte v2

Le titre de la feuille est « 1er palais / palais des fourmis ».

| Symbole sur la carte | Sens écrit par Diego | Dans le jeu actuel |
|---|---|---|
| Carré vert foncé | Tourelle qui fait tourner son œil et projette ses lasers quand elle te voit (confirmé par Diego) | Fait |
| Carré vert (teinte plus claire, signalé dans la légende) | Blocs qu'on peut bouger | Pas fait (confirmé : vert clair = blocs à pousser) |
| Carré vert clair avec symbole fourmi | Jeune fourmi, facile, à tuer en 2 coups d'épée | À régler : 1 coup aujourd'hui |
| Carré rouge avec symbole fourmi | Fourmi ado, pas facile, 3 coups d'épée | Pas fait |
| Carré orange avec symbole fourmi | Fourmi adulte, difficile, 5 coups d'épée | À régler : 2 coups aujourd'hui |
| Gros carré rouge (4 cases) avec symbole | Reine fourmi : pond des fourmis, 9 coups | Fait en partie (elle fait apparaître des fourmis) |
| Carré orange et rouge avec symbole | Roi fourmi : crache du feu | À refaire : il charge aujourd'hui, il ne crache pas de feu |
| Les trois fourmis, flèche vers un cœur | Attaque : te coupe 1 cœur | Fait en partie : les dégâts varient aujourd'hui |
| Carré marron avec point noir | Pot | Fait |
| Icône de clé jaune | Clé (petite clé) | Se ramasse, ne sert à rien |
| Icône de clé jaune avec tête noire | Grande clé | Pas fait |
| Carré rouge avec trait noir | Porte fermée à clé, s'ouvre avec la petite clé | Pas fait |
| Carré noir | Porte fermée à clé, s'ouvre avec la grande clé (voir décision du 19/12 : porte rouge à gros pavé noir) | Pas fait |
| Carré noir (légende « entrée ») | Entrée du palais | Fait (point de départ) |
| Gris | Mur | Fait |
| Jaune-vert clair | Tapis | Pas fait |
| Marron foncé, marron-orange, jaune, orange clair | Étages : -1, RC (rez-de-chaussée), 1, 2 | À corriger : les étages sont mal nommés aujourd'hui |
| Rose | Escalier en colimaçon | Fait en partie (point de reprise) |
| Violet clair | Échelle | Pas fait |
| Violet | Porte qui se ferme derrière toi | Fait |
| Goutte verte | Magic (potion de magie) | Pas fait comme objet à ramasser |
| Carré bleu et orange | Coffre | Fait en partie |
| Bleu | Blocs qui sortent du sol | Fait |
| Carré orange et bleu avec trait noir | Pokéball pour changer de mode | Fait (orbes orange et bleus, style 32x32) |
| Cœur entier, cœur, bijou, flèche orange | Butins et récompenses | Cœur, flèche : fait. Cœur entier, bijou : pas fait |

À confirmer :
- Les deux violets (échelle et porte qui se ferme) sont proches. Il faut les distinguer sur la carte.
- Le vert des tourelles et celui des blocs déplaçables se ressemblent. Les nombreux carrés verts en damier dans la salle en haut à gauche ressemblent à des blocs à pousser.
- Le noir sert à l'entrée, à des portes à grande clé et à des orbes ? Il faut le vérifier case par case.

## 3. Ennemis

| Ennemi | Couleur | Coups d'épée | Attaque |
|---|---|---|---|
| Jeune fourmi | vert clair | 2 | Te coupe 1 cœur |
| Fourmi ado | rouge | 3 | Te coupe 1 cœur |
| Fourmi adulte | orange | 5 | Te coupe 1 cœur |
| Reine fourmi | gros carré rouge | 9 | Pond des fourmis |
| Roi fourmi | orange et rouge | 10 | Crache du feu |
| Tourelle | vert | ne se tue pas (à confirmer) | Laser quand elle te voit |

Quand tu bats un monstre, tu gagnes soit une pièce, soit un cœur, soit une bombe (dit à l'oral). La carte montre aussi des flèches, un bijou et un cœur entier lâchés par des fourmis ou des coffres. À relier case par case.

## 4. Héros et interface

D'après `docs/interface-heros.jpg` :

- Les vies sont des cœurs, en haut à gauche.
- La magie est une barre verte (compteur de magie).
- Un carré orange montre l'objet sélectionné.
- Compteurs : flèches (21), bombes (8), pièces (401). Ce sont les valeurs de départ choisies par Diego.
- Le bouclier bleu bloque les attaques de face.
- Il y a des bottes sur le dessin. Le jeu actuel en fait des bottes de vitesse trouvées dans un coffre. **À confirmer.**
- Coffre : bleu foncé et bleu clair. Il donne une clé, un morceau de cœur ou un objet.

## 5. Contenu : les flèches noires (confirmé par Diego)

Règle de Diego : **les flèches noires indiquent ce qu'il y a sous les pots, dans les coffres et dans le corps des fourmis** (ce qu'ils lâchent quand on les ouvre ou les tue).

Fonctionnement sur la carte : un petit dessin dans la marge (clé, cœur, potion verte, flèche orange avec un nombre) est relié par une flèche noire à la case concernée.

- Dessin dans la marge : cœur rouge = la fourmi ou le coffre donne un cœur. Clé jaune = une clé. Goutte verte = potion de magie. « 10 → » et « 5 ↑ » en orange = 10 et 5 flèches (de tir). Bijou et cœur entier = récompense du roi et de la reine.
- Les deux colonnes de pots marron (en haut à droite et au centre) : la flèche vient d'une goutte verte, donc les pots donnent de la magie. Le mot « remplacer » dans la marge est à préciser.
- Les clés jaunes dessinées à gauche et au centre ouvrent des portes. Les flèches qui partent d'elles vers des coffres bleus indiquent le coffre qui contient chaque clé.
- Les cœurs rouges dessinés près des fourmis vert clair, au centre bas, sont des cœurs lâchés par ces fourmis.
- Les deux cœurs au-dessus de la salle du roi (en bas à droite) vont à la reine et au roi.

À faire avec Diego : relever les flèches une par une sur la photo, et noter pour chaque case « contenu : X ». Ce travail se fait avec le nouveau format de niveau (étape 1 de la feuille de route), où chaque pot, coffre et ennemi a un champ `contenu`.

## 6. Structure du palais

- La grande salle en haut à droite (orange clair, étage 2) est la salle du roi. Un couloir avec un tapis, une porte violette et un escalier rose y mène.
- Les salles jaunes (étage 1) sont en haut à gauche et au centre.
- Les zones marron-orange (RC) et marron foncé (-1) occupent le bas et la gauche, avec les grands blocs bleus.
- La salle de fourmis vert clair, au centre bas, est entourée de blocs bleus.
- Le point d'entrée est un carré noir. Il faut confirmer lequel.

## 7. Décisions de Diego (Q&R du 19 décembre 2026)

- Vert foncé = tourelle. Vert plus clair en damier = blocs à pousser.
- Violet clair = échelle. Violet foncé = porte qui se ferme derrière toi.
- Le mot « remplacer » en haut à droite : sans importance, à ignorer.
- Reine : 9 coups d'épée. Roi : 10 coups d'épée.
- Escalier rose et échelle relient tous les deux des étages.
- Valeurs de départ : 21 flèches, 8 bombes, 401 pièces.
- Bottes : objet de vitesse, dans un coffre.
- Bijou : il en faut 3 pour sortir une autre épée (nouvelle arme à définir).

- Entrée : la même qu'avant (case de départ du niveau v1, à retrouver sur la carte v2).
- Sortie : on prend le bijou du boss et on est téléporté à l'entrée du palais.
- Contenus : ils sont indiqués par les flèches noires de la carte (rien d'autre à décider).
- Le jeu n'est pas fini au-delà de ça : les 3 bijoux et la seconde épée viendront plus tard.
- Pas de troisième étage. Les étages sont donnés par la couleur des cases : -1, RC, 1 et 2.
- Navigation : on doit pouvoir naviguer entre les étages, avec une vue (un regard) par étage. Confirmé : un sélecteur d'étage et une vue de la carte par étage.

- Escalier rose et échelle : ils fonctionnent dans les deux sens (confirmé).

## 8. Questions encore ouvertes

1. Relever les contenus un par un sur la photo avec Diego (section 5).

Étape 6 (interface), préparées par le conteur le 19/12/2026, de la plus importante à la moins importante. Repères : `/aide/interface.jpg` (cadres 1 à 7 sur le dessin de l’enfant), `/aide/interface-objets.jpg` (objets a à g), `/aide/etages-legende.jpg` (couleurs des étages). Aucun dessin ne montre le sélecteur d'étage ni l'écran de carte : tout ce qui les concerne est une proposition.

2 à 6. Réponses de Diego (19-20/12/2026) : carte C (mini-carte + écran Carte), contenu C (salles visitées + points sur coffres et portes fermés), magie C (recharge seule jusqu'à la moitié), objets A (menu des objets en pause, b = boomerang, d marteau, e livre, f bouteille avec fée, g grappin), dessin B (barre couchée, pièce dorée). Détails à la fin de la section 9.

### Palais 2

Préparées par le conteur le 19/12/2026 (lecture de `docs/palais-2/carte.jpg` et `heros-robot.jpg`, détails dans `docs/HISTOIRE.md`, « Palais 2 »). De la plus bloquante à la moins importante.

7. **Vue du jeu.** La carte est vue de dessus, le robot est dessiné de profil. (A) vue de dessus comme le palais 1, le robot tire dans les 4 directions ; (B) jeu de côté avec des sauts (autre moteur, beaucoup plus de travail) ; (C) vue de dessus, mais le robot tire seulement devant lui (gauche/droite).
8. **Ce qu'est le gris et le marron.** Des scorpions sont dessinés sur le marron, et au palais 1 le gris était le mur. (A) gris = murs, marron et blanc = sols où l'on marche (le haut à gauche est un labyrinthe de murs gris) ; (B) marron = terre (on ne marche pas), gris = couloirs, blanc = salles ; (C) marron et blanc = deux étages différents.
9. **10 vies.** (A) 10 cœurs au départ, les morceaux de cœur en ajoutent ; (B) 10 essais : on recommence 10 fois avant la fin de la partie ; (C) les deux.
10. **Choisir son héros.** (A) écran de choix au début du palais 2 (Bonnet-Vert ou le robot) ; (B) on peut changer de héros pendant le jeu (menu ou endroit spécial) ; (C) le palais 2 se joue avec le robot seulement.
11. **Où est le roi scorpion ?** (A) le grand scorpion noir dessiné dans la salle marron au centre gauche ; (B) ailleurs (le grand carré noir à droite ?).
12. **Carrés de couleur** (une réponse par couleur, comme au palais 1 ?) : rouge (porte à petite clé ? autre monstre ?), vert foncé (tourelle ?), bleu foncé posé sur le gris (porte ? bloc qui sort du sol ?), noir (porte à grande clé ? entrée ?), violet (porte qui se ferme derrière toi ?), traits jaunes (porte ?), rectangle rouge de 2 cases en bas à droite.
13. **Les deux croix de carrés noirs** (centre gauche dans le marron ; haut centre avec un carré bleu au milieu) : (A) piège ; (B) blocs à pousser ; (C) autre.
14. **Le grand carré noir à droite** (avec la tache bleue à gauche) : (A) la capsule du Docteur L ; (B) la porte du roi scorpion ; (C) autre.
15. **Entrée et sortie.** (A) on entre par un des 3 carrés noirs du bas, la flèche → en haut à droite est la sortie ; (B) on entre par la flèche → ; (C) autre.
16. **Clé jaune et cadenas** (en haut, au-dessus du labyrinthe) : la clé ouvre le cadenas pour entrer dans le labyrinthe ? Et la clé de la salle marron du bas, elle ouvre quoi ?
17. **Boule composée** : elle fait quoi de plus ? (A) plusieurs boules en éventail ; (B) une grosse boule qui traverse les ennemis ; (C) autre. Et où est la capsule du Docteur L ?
18. **Le robot** : son nom ? La boule est verte comme sur le dessin ? Bonnet-Vert vient aussi dans le palais 2 ?

## 9. Décisions de Diego (19 décembre 2026, suite)

- Entrée : le héros arrive par le couloir orange (RC) qui descend jusqu'au bas de la feuille, au centre (sous la salle des jeunes fourmis). Voir l'agrandissement servi à `/aide/entree.jpg`.
- Étages séparés : un plan par étage (-1, RC, 1, 2) ; escaliers et échelles font changer d'étage.
- Format de niveau v2 : voir `docs/ARCHITECTURE.md`. Objets visibles dans la grille, et `r` « passage rouge » du niveau v1 converti en sol (recommandations de l'architecte, appliquées par défaut).
- Les deux carrés noirs au-dessus du couloir d'entrée (repères 1 et 2 de `/aide/entree.jpg`) sont l'**entrée du palais** (confirmé). Le héros part du couloir orange qui descend.
- Une case d'un étage qui touche une case d'un autre étage ne se traverse pas : on change d'étage **uniquement** par un escalier rose ou une échelle (confirmé).
- Escaliers roses (repères de `/aide/escaliers.jpg`, confirmés un par un) : 1 = étage 1 ↔ 2 (chemin du roi) ; 2 = RC ↔ -1 ; 3 = 1 ↔ RC ; 4 = 1 ↔ RC ; 5 = RC ↔ 1.
- La reine lâche la **grande clé** quand on la bat (dessin jaune au-dessus d'elle, voir `/aide/grande-cle.jpg`, confirmé).
- Carré D de `/aide/noirs.jpg` (salle marron foncé, au bout des flèches des clés) : c'est un **coffre** (bleu très foncé), pas une porte.
- Règle de lecture de Diego : un carré noir **entre deux cases de mur** est une **porte à grande clé**. (Les deux carrés noirs du couloir d'entrée restent l'entrée.)
- Exigence de Diego : on doit toujours pouvoir obtenir la grande clé sans être passé par une porte à grande clé (pas de boucle impossible). `tools/check_level.py` le vérifie : la reine, qui donne la grande clé, doit être atteignable sans ouvrir de porte noire.
- Carrés verts isolés (repères 2 à 7 de `/aide/verts.jpg`) : **tourelles**. Repère 1 (colonne verte) : le carré vert isolé est une tourelle, les autres sont des **blocs à pousser** (confirmé).
- Règle de jeu : les blocs à pousser **arrêtent les rayons des tourelles** (on peut s'en servir pour se protéger).
- Portes rouges : le trait noir (— ou |) indique seulement le sens de la porte ; c'est la même porte à petite clé (confirmé).
- Les signes « < < » (mur de droite, à côté d'une porte rouge) et « ⌟ » (à gauche de la salle marron foncé), voir `/aide/signes.jpg` : **passages secrets** (confirmé). Ils s'ouvrent **avec une bombe** (confirmé) : le mur se casse.
- Carré noir A (étage 1, case 28,11) : **passage ouvert**, pas une porte (confirmé ; sinon boucle impossible, la reine qui donne la grande clé étant derrière).
- Carrés noirs B (RC 12,19) et C (1 5,23) : **coffres** dont le contenu est tiré au hasard parmi les butins (confirmé). Nouveau contenu `hasard`.
- Échelles (confirmées) : -1 14,16 ↔ RC ; RC 27,21 ↔ 1 ; 1 32,17 ↔ RC (couloir de droite à l'étage 1).
- Contenus confirmés (19/12/2026) : coffre D = petite clé ; « 10 → » = 10 flèches pour chacune des deux fourmis ; roi = cœur entier + bijou ; 3e pot sans flèche = butin au hasard ; le carré bleu à trait noir dessiné près des « ⌟ » = un **orbe caché derrière le passage secret** de l'étage -1.
- Porte 1 27,3 (entre la salle de la reine et l'escalier du roi, carré rouge à **gros pavé noir**) : **porte à grande clé** (confirmé, `/aide/porte-roi.jpg`). Légende : rouge + trait fin = petite clé ; rouge + gros pavé noir = grande clé. Ordre : reine → grande clé → porte → roi.
- Bottes de vitesse : dans le **coffre B** (RC 12,19) (confirmé ; remplace le contenu au hasard). Le coffre C reste au hasard.
- Art (19/12/2026) : Diego laisse l'équipe **générer ou reprendre des sprites librement** pour viser un pixel art plus fin (32x32) et plus beau. Garde-fous : repères des dessins conservés ; jamais de sprites copiés d'un jeu existant ; éléments extérieurs uniquement en CC0/domaine public, source notée.
- Art (19/12/2026) : Diego valide la direction du prototype `art/prototype/style.html` (32x32, effets de lumière) « pour l'instant ».
- Décisions du 19/12/2026 (Diego : « go avec les recommandations ») : la porte violette 1 7,27 (salle en bas à gauche de l'étage 1) devient un passage ouvert, sinon on y est enfermé ; après une mort, les portes violettes refermées se rouvrent ; la bombe ne blesse plus le héros ; les blocs verts reviennent à leur place quand on quitte la salle ou après une mort.
- Difficulté (19/12/2026) : Diego a fini le palais à la manette sur la tablette et juge la difficulté **équilibrée**. Réglages actuels gardés : fourmis 2/3/5 coups, reine 9 coups et 4 petites fourmis au plus (une toutes les 4 s), roi 10 coups et 3 boules de feu en éventail toutes les ~2,5 s.
- Contact des boss (19/12/2026) : toucher la reine ou le roi blesse le héros (confirmé, gardé tel quel). Le roi n'a pas de bouclier : le bouclier bleu est celui du héros.
- Arc (19/12/2026) : le dessin ne montre pas d'arc, et Diego a remarqué que les flèches ne servaient à rien. Il choisit de mettre l'**arc dans le coffre C** (étage 1, 5,23), qui donnait avant un objet au hasard.
- Reine et roi redessinés d'après de vraies fourmis (19/12/2026) : Diego valide le nouveau look (« c'est parfait »), y compris la **cape violette du roi**, qui n'est pas sur la carte.
- Ailes de la reine (19/12/2026) : Diego choisit **B**, la reine perd ses ailes comme une vraie reine après son vol de noces ; il ne reste que deux petites marques dorées sur le thorax.
- Flèches (19/12/2026) : Diego choisit **B**, le héros part **sans flèches** ; le coffre de l'arc (C) donne l'arc **et 10 flèches** (nombre proposé par l'équipe, constante `ARC_ARROWS`). Les flèches lâchées par les fourmis s'ajoutent comme avant.
- Fin du palais (19/12/2026) : l'écran de fin (« Bravo ! 1 bijou sur 3 ») propose **CONTINUER À EXPLORER** (choisi par défaut) puis **REJOUER**. Continuer rend la main au héros à l'entrée du palais (là où le bijou le téléporte), avec tout ce qu'il a gardé : objets, cœurs, clés, coffres et portes ouverts, murs secrets cassés, reine et roi vaincus (la reine ne pond plus), bijou compté, temps de jeu. L'écran de fin ne revient pas ; REJOUER recharge la partie depuis le début.
- Étage −1 (19/12/2026) : Diego juge l'obscurité de l'étage −1 **parfaite** (gardée telle quelle). « Continuer à explorer » testé sur la tablette par Diego : tout marche.
- Taille d'affichage (19/12/2026) : le zoom automatique x2 sur la tablette convient à Diego (A, gardé).
- Fluidité (19/12/2026) : jeu fluide tout le temps sur la tablette (Diego).
- Pousser les blocs verts (19/12/2026) : appui d'environ 0,3 s contre le bloc jugé confortable (Diego, gardé).
- Carte (19/12/2026, étape 6, question 1) : Diego choisit **C**, les deux : un écran Carte en pause (bouton « Carte », bouton du haut de la manette, 4 onglets -1 / RC / 1 / 2) **et** une petite carte toujours visible dans un coin.
- Carte, contenu (19/12/2026, question 2) : **C**, seulement les salles visitées (le reste noir), avec un point sur les coffres et portes encore fermés de ces salles.
- Magie (19/12/2026, question 3) : **C**, la barre se remplit seule jusqu'à la moitié seulement ; les potions la remplissent au-delà.
- Objets du dessin du héros (19/12/2026, question 4) : **A**, c'est le **menu des objets**, à choisir pendant la pause ; on garde aussi le bouton « changer d'objet » comme aujourd'hui. L'objet **b (« Γ » rouge) est un boomerang** (Diego). Où le trouver et ce qu'il fait : à décider. Objets d, e, f, g : sens encore inconnu.
- Objets du dessin du héros, suite (20/12/2026) : d = **marteau**, e = **livre** (Diego dit « livre de Mudora »), f = **bouteille avec une fée**, g = **grappin** (« hook »). Ce sont des clins d'œil à Zelda : on les dessine à notre façon et on leur donne nos propres noms dans le jeu (pas de nom ni de sprite repris d'un jeu existant). Où les trouver et ce qu'ils font : à décider (palais suivants ?).
- Interface fidèle au dessin (20/12/2026, question 5) : **B**, on garde la barre de magie couchée et la pièce dorée.
- Carte et pause, réglages (20/12/2026) : on garde le **trait de moitié** sur la barre de magie ; **Start pendant la carte ouvre la pause** (au lieu de fermer la carte) ; les **portes violettes** ont aussi un point sur la carte ; **choisir un objet dans la pause reprend le jeu** tout de suite ; une « salle » de la carte = un espace sans porte (le grand hall du RC se dévoile d'un coup), validé.
- Sauvegarde (20/12/2026, étape 7) : **A + C**. Sauvegarde **automatique** de toute la progression (coffres, clés, objets, portes, boss) ; écran titre **CONTINUER** / **NOUVELLE PARTIE**. Et **2 points de sauvegarde** : à l'**entrée** et **juste avant la salle de la reine** ; en reprenant une partie ou après une mort, le héros repart du dernier point touché. Case exacte du 2e point : à proposer sur la carte.
- Sons et musique (20/12/2026, étape 7) : **C**. Bruitages (épée, coffre, clé, porte, coup reçu, boss, bijou…) **et** petite musique rétro en boucle, avec un air différent pour les boss, le tout créé par nous dans le code (rien repris d'un autre jeu) ; **bouton pour couper la musique ou tout le son**.
- Point de sauvegarde de la reine (20/12/2026) : **étage 1, case 17,3** (salle juste avant la porte de la reine), validé par Diego (`/aide/sauvegarde-reine.png`).
- Reprise après une mort (20/12/2026) : **A**, le héros repart **seulement du dernier point de sauvegarde** (entrée ou case 1 17,3) ; les escaliers roses ne sont plus des points de reprise mais soignent toujours de 2 cœurs.
- Sauvegarde, détails validés (20/12/2026) : le **roi** aussi revient avec tous ses PV après une mort ; **CONTINUER redonne tous les cœurs** ; **REJOUER** (fin) ramène au titre (CONTINUER / NOUVELLE PARTIE, rien effacé sans confirmation) ; les **fourmis vaincues restent vaincues** après un rechargement.
- Musique, retour d'écoute (20/12/2026) : Diego veut des airs **un peu plus calmes** et un son **plus « Super Nintendo » que « NES »** (sons plus ronds et riches, pas de bips carrés : sans reprendre aucun air ni échantillon existant) ; le **roi doit avoir son propre air**.
- Musique, 2e écoute (20/12/2026) : « bof ». Diego veut l'**ambiance des RPG Super Nintendo comme Chrono Trigger ou Secret of Mana** (instruments doux et riches, écho, harmonies plus colorées), toujours **plus calme**, et un **air propre au roi**. Règle : on s'inspire du style, **jamais** d'une mélodie ou d'un son de ces jeux ; tous les airs sont composés pour le palais.
- Musique, 3e version (20/12/2026) : style RPG Super Nintendo, compositions originales, air propre au roi : **validée par Diego (« top »)**.

## 10. Palais 2 : le monde méchant (« Projet Liberrty 3 », 19 décembre 2026)

Sources : `docs/palais-2/carte.jpg` (plan), `docs/palais-2/heros-robot.jpg` (nouveau héros). Ce qui suit est ce que Diego a dit ; le reste est en questions (section 8 ou `docs/HISTOIRE.md`).

- Le « Projet Liberrty 3 » devient le **2e palais** du Palais des fourmis : la **session « monde méchant »**.
- But : **achever le roi scorpion**.
- Carrés **vert clair** et **roses** de la carte : des **petits scorpions** (3 coups).
- **Roi scorpion** : 50 coups.
- Il y a des **morceaux de cœur**. On commence avec **10 vies**.
- Nouveauté de ce palais : **d'autres héros** au choix, chacun avec **ses propres capacités**, sur le même moteur que le palais 1.
- Nouveau héros (dessin `heros-robot.jpg`) : un robot en armure bleue, visage orange, un bras-canon. Diego le décrit comme « une sorte de Megaman » : on reprend **le dessin de la famille**, jamais le personnage, le nom ou les images d'un jeu existant.
- Son tir : des **petites boules d'énergie** ; une **boule chargée** (on maintient le tir pour la charger) ; une **boule composée** débloquée après une amélioration donnée par **la capsule du Docteur L**.
- Vue (19/12/2026, réponse A) : le palais 2 est **vu de dessus** comme le palais 1, même moteur ; le robot tire dans les **4 directions**.
- Couleurs de la carte (19/12/2026, réponse C) : le **marron** et le **blanc** sont **deux étages différents**.
- Étages (19/12/2026, réponse A) : le **blanc est en haut** (étage 1), le **marron en bas** (sous-sol, le terrier des scorpions). Comment on passe de l'un à l'autre : à demander (escaliers/échelles parmi les carrés de couleur ?).
- Gris (19/12/2026, réponse A) : le **gris est un mur**, on ne passe pas dessus.
- Vies (20/12/2026, réponse C) : **10 cœurs** au départ (les morceaux de cœur en ajoutent) **et 10 essais** : à chaque mort on repart au point de reprise avec un essai de moins ; à 0 essai, on recommence le palais 2. Plafond de cœurs : à demander.
- Choix du héros (20/12/2026, réponse B) : un **écran de choix du héros** avant d'entrer dans un palais ; **n'importe quel héros dans n'importe quel palais** (Bonnet-Vert peut faire le palais 2, le robot le palais 1). Conséquence : chaque palais doit rester faisable avec chaque héros (ex. murs secrets à la bombe pour le robot).
- Objets du robot (20/12/2026, réponse A) : le robot ramasse et utilise les **mêmes objets que Bonnet-Vert** (bombes, clés, potions…) ; seule l'arme change : le **canon** remplace l'épée et l'arc. Bouclier du robot : à demander.
- Roi scorpion (20/12/2026, réponse A) : c'est le **grand scorpion noir** de la petite salle marron (sous-sol), à gauche du centre de la carte ; le **cœur rouge** dessiné à sa droite est **sa récompense** quand on le bat.
- Dégâts (20/12/2026, réponse A) : les « coups » sont des points de vie. Petite boule ou coup d'épée = **1** ; boule chargée = **3** (le niveau de charge intermédiaire et la boule composée restent à régler). Petits scorpions 3 PV, roi scorpion 50 PV.
- Boule composée (20/12/2026, réponse A) : **3 boules en éventail**. La capsule du Docteur L **n'est pas sur la carte** (20/12/2026, réponse C) : l'équipe propose un emplacement, Diego valide.
- Gros carré noir 2×2 à droite (20/12/2026, réponse A) : un **trou / passage qui descend au sous-sol marron**. Sens de la tache bleue à côté : non précisé.
- Entrée (20/12/2026, réponse A) : la **flèche →** en haut à droite marque **l'entrée** ; le héros arrive au **carré bleu** posé sur le mur gris, dans l'étage blanc.
- Carrés bleus sur les murs gris (20/12/2026, réponse A) : des **passages ouverts** (on traverse le mur à cet endroit).
- Carrés rouges (20/12/2026, réponse A) : des **pots** à casser, avec du butin. Le rectangle rouge de 2 cases (en bas à droite) : sens à confirmer (pot double ?).
- Carrés vert foncé (20/12/2026, réponse A) : des **tourelles** qui tirent des rayons, comme au palais 1.
- Petits carrés noirs (20/12/2026, réponse A) : des **portes à grande clé** (même règle qu'au palais 1). Attention à la transcription : vérifier qu'aucune porte noire ne bloque la grande clé (`check_level.py`), 
- Clés (20/12/2026, réponse A) : la clé jaune **en haut à gauche** (au-dessus du labyrinthe) est la **grande clé** ; le **petit cadenas** dessous veut dire qu'elle est enfermée et qu'il faut une **petite clé** pour l'atteindre. La clé jaune de la **salle marron du bas** est une **petite clé**. Ordre : petite clé (bas) → cadenas → grande clé (haut) → portes noires.
- Traits jaunes (20/12/2026, réponse B) : des **portes qui s'ouvrent seules** quand tous les scorpions de la salle sont vaincus (labyrinthe en haut à gauche ; bord droit de la salle marron du bas).
- Croix de carrés noirs (20/12/2026, réponse A) : des **pièges** (pics qui sortent du sol ou trou). Les deux : croix avec carré bleu au centre (salle blanche du haut) et damier en croix (sous-sol, à gauche du roi). Type exact de piège et rôle du carré bleu central : proposition de l'équipe.
- Carré violet (20/12/2026, réponse A) : une **porte violette** comme au palais 1 (se ferme derrière le héros, se rouvre quand les ennemis de la salle sont vaincus).
- Cœur en haut à droite (20/12/2026, réponse A) : un **morceau de cœur** (4 morceaux = 1 cœur, comme au palais 1, nombre gardé par défaut). Attention : le code plafonne la vie à 10 cœurs (`give()`), or le palais 2 commence à 10 cœurs.
- Plafond de vie (20/12/2026, réponse A) : **20 cœurs au maximum, dans les deux palais** (le code passe de 20 à 40 demi-cœurs).
- Bijou (20/12/2026, réponse A) : le roi scorpion garde le **2e bijou** de l'Épée aux 3 bijoux ; l'écran de fin compte les bijoux gagnés (« 2 bijoux sur 3 »).
- Nom du robot (20/12/2026, réponse C) : **L-1**, le premier robot du Docteur L.
- Bouclier de L-1 (20/12/2026, réponse A) : **pas de bouclier** ; sa compensation est d'attaquer de loin (aucun autre bonus ajouté).
- Scorpions (20/12/2026, réponse B) : deux comportements. **Vert clair** : marche vers le héros et **pince** (contact). **Rose** : reste **à distance** et **crache du poison** (projectile). Tous deux 3 PV.
- Coffres et L-1 (20/12/2026, réponse B) : L-1 ouvre un coffre en **marchant contre lui un court instant** (comme pour pousser un bloc vert, ~0,3 s). Les boules ne les ouvrent pas. Bonnet-Vert garde l'épée pour les ouvrir.
- **Délégation (20/12/2026)** : Diego laisse l'équipe prendre **l'option A** de toutes les questions restantes jusqu'à la première version jouable du palais 2 ; il jugera sur la version et le résumé des choix. Réponses carte : `docs/palais-2/TRANSCRIPTION.md`, « Réponses de Diego ».
- Choix A pris par délégation (à juger par Diego) : capsule du Docteur L dans la cachette de la porte noire 51,26 (capsule en 52,26) ; pas de niveau de charge intermédiaire (petite boule 1, chargée 3) ; chaque boule de l'éventail fait **2** dégâts ; charge pleine en 1 s ; L-1 garde l'éclat ; bouton « TIR » ; boules vertes ; poison violet ; les 10 essais s'affichent près des cœurs ; écran titre → choix du palais → choix du héros ; trésors des cachettes choisis par l'équipe (pièces, cœur, bombes).
- Choix A pris par délégation, étape 7 (à juger par Diego) : 2 points de sauvegarde au palais 2 (sous-sol -1 40,23 sous l'arrivée du trou ; -1 18,12 dans le couloir juste avant la porte noire du roi scorpion) ; au palais 2, une porte violette ne se referme pas derrière le héros si la salle où il entre n'a aucun ennemi vivant (sinon on restait enfermé en 1 45,21, entre la porte violette 45,20 et la porte noire 45,22) ; palais 1 inchangé. Question : appliquer la même règle au palais 1 ? (6 de ses portes violettes donnent sur une salle sans ennemi.)
