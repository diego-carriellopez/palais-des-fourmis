# Transcription de la carte v2 (étape 2)

Source : `docs/carte-v2.jpg`. Résultat : `data/palais-1/` (format v2, voir `docs/ARCHITECTURE.md`).
Images à vérifier sur la tablette : `/aide/transcription-1.png`, `/aide/transcription-rc.png`,
`/aide/transcription-m1.png`, `/aide/transcription-2.png` (photo à gauche, cases de l'étage entourées
en cyan ; rendu du fichier à droite).

## Grille

- 41 colonnes x 30 lignes. `x` = colonne (0 à gauche), `y` = ligne (0 en haut), les mêmes sur les 4 étages.
- Repères sur la photo : la case 0,0 est le coin en haut à gauche, au niveau du mur du haut de la
  première salle (le mur gauche de cette salle est la colonne 2). La colonne 22 passe sous l'entrée.
- Pour retrouver une case sur la photo : la colonne « (px) » des tableaux donne le centre de la case
  en pixels de `docs/carte-v2.jpg` (2212 x 1659).

| Étage | Fichier | Cases hors mur (sol, objets, portes, escaliers) |
|---|---|---|
| -1 | `etage-m1.txt` | 29 |
| RC | `etage-rc.txt` | 182 |
| 1 | `etage-1.txt` | 319 |
| 2 | `etage-2.txt` | 40 |

## Méthode (outils de `tools/carte-v2/`)

1. `track.py` : repère les lignes du quadrillage imprimé et les suit pas à pas
   (la feuille est pliée : les lignes ne sont pas droites) → `grid.json`.
   `overlay.py` dessine la grille sur la photo pour contrôle.
2. `sample.py` : couleur médiane et part d'encre de chaque case → `cells.json`.
3. `classify.py` : premier classement automatique par couleur (brouillon). `review.py` produit des
   agrandissements photo + grille + caractère proposé ; chaque zone a été relue à l'œil.
4. `master.txt` : la carte relue à la main, un caractère par case, avec les couleurs de la photo
   (`d` -1, `o` RC, `y` 1, `l` 2, puis les mêmes lettres que le format v2 pour le reste).
   **C'est la référence** : pour corriger une case, modifier `master.txt` (ou `setcells.py`)
   puis relancer `split.py`.
5. `split.py` : répartit `master.txt` dans les quatre fichiers d'étage (objets et portes prennent l'étage
   du sol le plus proche, murs copiés sur chaque étage qu'ils bordent, escaliers et échelles sur les
   deux étages de leur lien).
6. `compare.py` : images de comparaison de `dist/aide/`.

Commandes : `.venv/bin/python tools/carte-v2/split.py` puis `.venv/bin/python tools/carte-v2/compare.py tools/carte-v2/cells.json`.

## Résultat de `tools/check_level.py data/palais-1/`

0 erreur, 1 avertissement (pot 12,7 sans contenu : butin au hasard, voulu). Le niveau est construit par
défaut par `tools/build.py`. Les 7 portes rouges s'ouvrent avec les 7 petites clés, la reine (grande clé)
est atteignable sans porte noire, le roi aussi.

## Décisions de Diego sur les doutes de la première transcription

| Doute | Décision |
|---|---|
| 1. A (1, 28,11) | passage ouvert (sol), pas une porte noire |
| 2. échelle 32,17 | confirmée 1 ↔ RC (le couloir 32,14-16 reste à l'étage 1) |
| 4. B (RC 12,19) | coffre, contenu `hasard` (tiré au sort à l'ouverture) |
| 5. C (1 5,23) | coffre, contenu `hasard` |
| 6. D (-1 10,15) | coffre, `petite-cle` |
| 10. carré bleu hors palais (7,13) | **orbe caché** derrière le passage secret « ⌟ » de l'étage -1 (voir plus bas) |
| 11. « 10 → » | 10 flèches pour chacune des deux fourmis |
| 12. roi | `coeur-entier` + le bijou (ligne `fin`) |
| flèches non reliées | pot 12,7 sans ligne = butin au hasard ; B et C = `hasard` |

## Escaliers et échelles

Escaliers (confirmés par Diego, repères de `/aide/escaliers.jpg`) :

| Repère | Case | Lien |
|---|---|---|
| 1 | 30,3 | 1 ↔ 2 (chemin du roi) |
| 2 | 10,21 | RC ↔ -1 |
| 3 | 8,24 | 1 ↔ RC |
| 4 | 8,27 | 1 ↔ RC |
| 5 | 27,18 | RC ↔ 1 |

Échelles (violet clair, plus rose que les portes violettes ; même teinte que le carré « ÉCHELLE » de
la légende), **confirmées par Diego** :

| Case (px) | Lien | Pourquoi |
|---|---|---|
| 14,16 (756,944) | -1 ↔ RC | entre la salle marron foncé (au-dessus) et la grande zone RC (en dessous) |
| 27,21 (1208,1106) | RC ↔ 1 | entre la zone RC des jeunes fourmis (à gauche) et le petit couloir jaune (à droite) |
| 32,17 (1372,961) | 1 ↔ RC | dans le couloir de droite, sous la porte rouge 32,14 |

Les autres carrés violets sont lus comme **portes qui se referment** : ils séparent deux cases du même
étage (5,6 ; 20,3 ; 33,3 ; 26,9 ; 13,14 ; 10,17 ; 6,18 ; 8,18 ; 29,19 ; 7,27). Leur teinte est
parfois entre les deux violets (5,6 ; 26,9 ; 10,17 ; 13,14 ; 6,18 ; 8,18 ; 29,19) : c'est le contexte
qui a décidé.

## Passages secrets (`s`, décision de Diego, `/aide/signes.jpg`)

| Étage | Case (px) | Signe | Certitude |
|---|---|---|---|
| 1 | 33,15 (1405,893) | « < » dessiné sur le mur de droite | bonne |
| 1 | 33,16 (1405,928) | second « < » | bonne |
| -1 | 9,14 (577,875) | « ⌟ » à gauche de la salle marron foncé | moyenne (voir ci-dessous) |

- Les deux « < » ouvrent sur deux cases jaunes hors du palais (1, 34,15 et 34,16), une petite cachette.
- Cachette de l'orbe (« ⌟ », Diego : l'orbe dessiné hors du palais est caché derrière ce passage) :
  à l'étage -1, `s` en 9,14, puis sol -1 en 8,14 et 8,13, et l'orbe `O` en 7,13 (là où il est dessiné,
  503,840), murs autour. Les deux « ⌟ » sont dessinés en 8,14 (papier) et 9,15 (mur, à côté du coffre D) :
  j'ai mis le passage en 9,14 plutôt qu'en 9,15 parce que 9,15 ne touche la salle que par le coffre D
  (solide), on ne pourrait pas l'atteindre. À confirmer si Diego le voulait ailleurs.
- Dans le jeu : `s` est solide (`wallTileAt`) et listé dans le champ `secrets` [{f,x,y}] du JSON.
  `check_level.py` les considère franchissables (message « info »).

## Cases encore douteuses (mineures, 13)

Chaque ligne : étage, case (centre en px sur la photo), ce qui est transcrit, l'autre lecture possible.
Numéros de la première transcription ; les doutes 1, 2, 4, 5, 6, 9, 10, 11 et 12 sont tranchés (tableau plus haut).

3. **1, 34,15 et 34,16 (1438,891-925) : cachette jaune** derrière les « < », mise à l'étage 1 (couleur jaune).
7. **1, 10,7 et 11,7 (617,638 / 652,639) : pots `coeur` et `petite-cle`.** Les flèches du cœur et de la
   clé de la marge gauche (vers x 240-390, y 840) se croisent avant d'arriver aux pots : les deux
   contenus peuvent être inversés. Le 3e pot 12,7 (687,639) n'a pas de flèche : butin au hasard (décision de Diego).
8. **1, 5,24 et 5,25 (404,1243 / 402,1282) : tourelle + bloc vert.** Deux carrés vert foncé l'un sous
   l'autre ; le repère 6 de `/aide/verts.jpg` entoure celui du haut. Comme pour le repère 1, j'ai mis la
   tourelle en haut et un bloc à pousser en bas. Deux tourelles fermeraient le passage vers les coffres
   du bas à gauche.
13. **Colonnes orange plus foncé dans les salles jaunes** : 14,1-5 (760,440-575), 23,7-11 (1062,630-770),
    10,8-10 (616,670-740). Lues comme du sol jaune (étage 1), feutre différent. Pareil pour la colonne
    plus claire 14,17-23 dans la zone RC.
14. **RC, 24,23 (1109,1181) : bleu très foncé → bloc bleu.** Autre lecture : coffre (bleu foncé).
15. **18,26 et 19,26 (903,1300 / 939,1298) : orange à moitié colorié sous le couloir du bas** : laissé
    en papier. Autre lecture : petite niche RC.
16. **30,11 et 31,11 (1300,765 / 1335,764) : cases blanches dans le mur** sous la salle jaune de droite :
    mises en mur.
17. **15,16 (792,944) : gris-marron** à droite de l'échelle 14,16 : mis en mur. Autre lecture : sol -1.
18. **Colonne 28, lignes 1 à 6 (1213,454…) : mur avec un trait jaune** dessiné dedans : mis en mur.
19. **RC, 22,24 (1047,1222) : entrée E1** dans la rangée de mur : elle relie la salle des jeunes fourmis
    (22,23) au couloir (22,25). E2 = RC 27,25, dans le couloir.
20. **Départ RC 22,26 (1047,1293)** : première case du couloir qui descend sous E1. Le couloir continue
    jusqu'à 22,28 (tache d'encre verte autour : murs 21,26-28 devinés).
21. **1, 16,3 et 17,5 : `coeur` chacune** : la flèche du cœur rouge en haut (760,350) a deux pointes.
22. **1, 3,3 (363,493) : tourelle (repère 7)** et tout le damier vert de la salle en haut à gauche en blocs
    à pousser (9,1 ; 11,1 ; 8,2 ; 11,2 ; 19,2 ; 8,3 ; 9,3 ; 12,3 ; 18,3 ; 7,4 ; 11,4 ; 19,4 ; 8,5).
    Les carrés isolés 3,3 ; 3,10 ; 14,7 ; 18,7 ; 17,13 ; 33,9 ; 5,24 sont les tourelles (repères 7, 2, 1, 3, 4, 5, 6).

## Flèches de contenu

Toutes tranchées. Reliées (voir `objets.txt`) : goutte verte → 5 pots du haut (magie) ; « 5 ↑ » → fourmi adulte 6,3 ;
« 10 → » → fourmis 16,1 et 17,1 ; cœur du haut → fourmis 16,3 et 17,5 ; grande clé → reine ;
clé du haut de la marge → coffre 7,10 ; clé du bas de la marge → coffres 15,13 et 25,13 (et D) ;
cœur + clé de la marge → pots 10,7 et 11,7 (ordre peut-être inversé, doute 7) ; goutte verte du bas → fourmi ado 6,16 ;
deux clés du bas → coffres 1,27 et 2,27 ; cœur « ATTAQUE » → les 6 jeunes fourmis ; bijou + cœur de la
marge droite → roi.

Sans flèche : pot 12,7 et coffres B, C → butin au hasard (décision de Diego). Les autres fourmis (ado 4,8 ;
7,8 ; 15,9 ; 11,13 ; 30,17 ; jeune 28,9) n'ont pas de flèche : butin au hasard.

## Zones illisibles

- Tache d'encre verte en bas au centre (x 950-1300, y 1300-1560) : seul le couloir 22,25-28 y passe.
- Pli central vertical (x ≈ 1105) : la grille y est suivie correctement (contrôlé sur les agrandissements).
- Pli horizontal (y ≈ 780-900) : les couleurs y sont assombries (couloir 32,14-16 marron mais mis à l'étage 1).
