# Transcription de la carte du palais 2 (brouillon)

Source : `docs/palais-2/carte.jpg` (2212 x 1659 px). Résultat **brouillon** dans `tools/carte-p2/`
(`master.txt`, `etage-1.txt`, `etage-m1.txt`, `objets.txt`). Rien n'est encore installé dans `data/palais-2/` :
un builder le fera après les réponses de Diego et l'ajout des nouveaux caractères à `tools/level_v2.py`.

Images à regarder :
- `controle-transcription.png` : la photo, la grille calée (cyan) et les **cases douteuses entourées en jaune, numérotées** (numéros = liste plus bas) ;
- `comparaison.png` : la photo (à gauche) et la carte reconstruite depuis `master.txt` (à droite), mêmes cases ;
- `etages.png` : les deux fichiers d'étage (blanc à gauche, marron à droite).

## Grille

- **54 colonnes x 39 lignes**. `x` = colonne (0 à gauche), `y` = ligne (0 en haut), les mêmes sur les deux étages.
- Repères : le mur gris du haut est la ligne 2 ; la case 15,1 (au-dessus du mur) est la clé jaune du haut à gauche ;
  l'entrée (carré bleu à gauche de la flèche) est 40,4 ; le mur du bas est la ligne 38.
- Le palais occupe x 0-53, y 0-38 ; dehors = espace. Étage 1 : 564 cases marchables, étage -1 : 874.

## Méthode (outils de `tools/carte-p2/`, copiés de `tools/carte-v2/` et adaptés)

1. `track.py` : suit les lignes du quadrillage imprimé (photo en perspective et froissée) → `grid.json`.
   Dans les grandes zones peintes en marron, le quadrillage ne se voit plus et le suivi y dérive.
2. `smooth.py` (nouveau) : garde seulement les points de ligne pris sur le papier non peint et ajuste un
   modèle lisse (polynôme 2D de degré 5, écart moyen 1 à 1,7 px pour des cases de ~33 px) → `grid-smooth.json`.
   Ajoute 2 lignes au-dessus du mur du haut (la clé est dessinée hors du palais).
3. `sample.py` : couleur médiane et part de noir de chaque case → `cells.json`.
4. `classify.py` : premier classement par couleur (palette du palais 2) → `raw.txt` (brouillon automatique).
   `review.py` : agrandissements photo + grille + coordonnées, relus à l'œil zone par zone.
5. `make_master.py` : la **première lecture à la main**, écrite zone par zone (commentée) → `master.txt`.
   **`master.txt` est la référence** : pour corriger une case, modifier `master.txt` puis relancer `split.py`
   (relancer `make_master.py` écraserait les corrections).
6. `split.py` : répartit `master.txt` en `etage-1.txt` (blanc) et `etage-m1.txt` (marron), comme pour le palais 1 :
   objets et portes prennent l'étage du sol le plus proche, murs copiés sur chaque étage qu'ils bordent,
   échelles écrites sur les deux étages, l'autre étage devient du vide entouré de mur.
7. `check_p2.py` : première vérification de jouabilité. **Remplacé** (20/12/2026) par `python3 tools/check_level.py data/brouillon-palais-2/`, qui connaît maintenant les nouveaux caractères (`docs/ARCHITECTURE.md`, « Éléments du palais 2 »).
8. `controle.py` : les trois images de `docs/palais-2/`.

Commandes (depuis `palais-des-fourmis/`) :
`python3 tools/carte-p2/split.py && cp tools/carte-p2/etage-1.txt tools/carte-p2/etage-m1.txt tools/carte-p2/objets.txt data/brouillon-palais-2/ && python3 tools/check_level.py data/brouillon-palais-2/ && .venv/bin/python tools/carte-p2/controle.py`

## Légende

Caractères existants du format v2 : `#` mur, `.` sol, ` ` dehors, `E` entrée, `P` pot, `T` tourelle,
`n` porte noire (grande clé), `r` porte à petite clé (le **cadenas**), `v` porte violette, `H` échelle.
Carré bleu sur un mur = passage ouvert → simple sol `.`.

**Nouveaux caractères proposés** (libres dans la légende v2, à ajouter à `level_v2.py`) :

| Car. | Sens | Type dans `objets.txt` |
|---|---|---|
| `V` | scorpion vert (vert clair : marche et pince, 3 PV) | `scorpion-vert` |
| `S` | scorpion rose (crache du poison à distance, 3 PV) | `scorpion-rose` |
| `Z` | roi scorpion, bloc 2x2 comme `R`/`K` (50 PV) | `roi-scorpion` |
| `*` | objet posé par terre (clé, morceau de cœur) | `sol` + contenu |
| `^` | piège (terrain) | — |
| `j` | porte jaune : s'ouvre quand la salle est vidée (terrain) | — |
| `D` | trou qui descend au sous-sol (terrain) | lien `trou` |

Nouveau lien proposé, à sens unique : `lien trou 1 49,15 -> -1 40,22` (toutes les cases `D` y mènent).
Nouvelle ligne de fin : `fin roi-scorpion bijou -> entree`.

Dans `master.txt` (classes de la photo) : `d` sol marron (-1), `w` sol blanc (1), `B` carré bleu (passage).

## Ce que l'équipe a PROPOSÉ (pas sur le dessin)

- **Échelles** (`H`, sur les deux étages) : le dessin ne montre aucun escalier, mais trois endroits relient une zone
  marron et une zone blanche : les carrés bleus **22,22** et **43,26** (passages dans un mur entre marron et blanc)
  et la porte jaune **38,33-35** (salle marron du bas → salle blanche du bas à droite). J'y ai mis des échelles
  -1 ↔ 1 (22,22 ; 43,26 ; 39,34 derrière la porte jaune). Elles servent aussi à **remonter** après le trou.
- **Trou** (doute 2) : arrivée au sous-sol en **-1 40,22** (salle marron de droite, juste sous le trou en x).
- **Zone du trou fermée** : à droite du mur 46, le dessin n'a pas de mur en haut ni à droite (bord de la feuille).
  J'ai ajouté le mur 46-53 de la ligne 11 et le mur de la colonne 53 (lignes 11-22).
- Couloir **45,21** mis en sol entre la porte violette 45,20 et la porte noire 45,22 (doute 6).
- **16,12** mis en sol (gris sur la photo) pour que la porte jaune 15,12 ouvre sur le couloir du roi (doute 4).

## Jouabilité (`check_p2.py`)

Départ 1 40,4 → salle d'entrée → passage bleu 29,11 (entre les pièges de la croix) → grande salle blanche →
tache bleue 46,16-17 → trou → sous-sol (-1 40,22) → toute la zone marron : petite clé 32,32 → cadenas 15,2 →
grande clé 15,1 → les 8 portes noires. Le roi est atteignable ; aucune case marchable isolée.

Ce qu'il faut savoir :
- **Le roi ne demande aucune clé** : on y va par le couloir de la ligne 12 et la porte jaune 15,12. La grande
  clé n'ouvre que des portes « de côté » (doute 7 et 8) : elle ne sert presque à rien. À voir avec Diego (doute 5).
- **Sans les échelles proposées**, on ne remonte jamais du sous-sol, et la salle blanche du bas à droite
  (porte jaune, porte noire 39,30) n'est pas atteignable depuis l'étage blanc.
- Portes jaunes et violettes, pièges, pots et scorpions sont comptés comme franchissables.

### check_level.py sur le brouillon (20/12/2026)

Installé dans `data/brouillon-palais-2/` (pas dans le jeu : `build.py` ne prend que `data/palais-*`).
`python3 tools/check_level.py data/brouillon-palais-2/` : **0 erreur, 0 avertissement** ; aucune correction de
transcription n'a été nécessaire. Le trou est atteint, on remonte du sous-sol par les échelles proposées sans clé,
le roi scorpion, la petite clé, la grande clé et le morceau de cœur sont atteignables, toutes les portes noires s'ouvrent.

Ce que le vérificateur montre sur les **portes jaunes** (règle codée : la porte s'ouvre quand tous les ennemis
d'**un** de ses côtés sont vaincus ; un côté = les cases reliées sans traverser mur, porte, échelle ou trou) :
- **-1 15,12** (couloir du roi) : côté est = seulement le roi scorpion (29 cases) ; côté ouest = **tout** le sous-sol
  (842 cases, les 10 petits scorpions marron). Pour atteindre le roi, il faut donc tuer les 10 scorpions du sous-sol.
- **-1 38,33-35** : un seul côté avec des ennemis, le même sous-sol entier (les 10 mêmes scorpions).
- Le sous-sol marron est une seule grande « salle » (murs avec ouvertures partout) : « vider la salle » veut dire
  vider tout le sous-sol. **Question 13 pour Diego : quels scorpions ouvrent chaque porte jaune ?** (tous ceux du
  sous-sol, ceux de la pièce la plus proche, ou un nombre écrit à part ?) — rejoint le doute 4.

## Cases douteuses (les plus importantes d'abord)

Chaque ligne : case(s), ce que j'ai lu, **question pour Diego**. Numéros = `controle-transcription.png`.

1. **22,22 et 43,26 : carrés bleus sur un mur entre une zone marron et une zone blanche.** Ce sont les seuls
   passages entre les deux couleurs. Lu comme échelles -1 ↔ 1 (proposition). **Ici, on change d'étage par une échelle ?**
2. **Trou 49-51,15-17.** Dessiné ~3x3 carreaux (Diego a dit 2x2) ; il est à droite du mur, dans une zone sans mur
   en haut ni à droite ; on y entre par la tache bleue 46-47,16-17 (lue comme passage). Arrivée proposée -1 40,22.
   **La tache bleue est bien l'entrée du trou ? Et on tombe dans la salle marron de droite ?**
3. **Porte jaune 38,33-35 → salle blanche du bas à droite.** Elle relie le marron (sous-sol) à du blanc (étage 1).
   J'ai mis une échelle juste derrière (39,34). **D'accord, ou cette salle est-elle au sous-sol ?**
4. **Porte jaune 15,12** (trait jaune vertical 15,11-12) dans le couloir qui mène au roi ; la case 16,12 est grise
   sur la photo, mise en sol. Le labyrinthe n'a pas de scorpion. **Quelle salle faut-il vider pour l'ouvrir ?**
5. **Roi scorpion** dessiné sur 20-26 x 13-15, mis en bloc 2x2 en 22-23,14-15 dans sa petite salle (20-25,12-15),
   ouverte sur le couloir de la ligne 12. **Faut-il une porte noire (grande clé) devant le roi ?** Sinon la grande clé ne sert presque à rien.
6. **Porte violette 45,20 puis porte noire 45,22** : lu comme un petit couloir (45,21 en sol) de la grande salle
   blanche vers la salle blanche C (en bas à droite). **C'est bien ce chemin ?**
7. **Portes noires 50,26 et 50,28 (salle C) et 39,30 (salle du bas à droite)** : posées dans la salle contre le mur,
   elles ne ferment rien. **Où mènent-elles ? (dehors, une cachette, autre chose ?)**
8. **Portes noires contre le mur du bas 1,37 ; 13,37 ; 23,37 et 23,28** (coin de la bande marron) : même problème.
   **Portes vers dehors, passages secrets, ou pièges ?**
9. **Cadenas 15,2 et grande clé 15,1** : la clé est dessinée au-dessus du mur du haut, hors du palais ; lue comme une
   petite niche derrière le cadenas. **C'est ça ?**
10. **Croix de la salle blanche du haut** : le carré bleu est sur le mur (29,11, lu passage) ; pièges en 29,10, 28,12,
    30,12, 29,13 ; le centre 29,12 est blanc. **Le bleu est un passage entouré de pièges ?**
11. **Petite clé 32,32 et morceau de cœur 37,3 posés par terre** (pas de coffre dessiné) : nouveau type `sol`. **OK ?**
12. **Rectangle rouge 45-46,35** : lu comme deux pots côte à côte. **Pot double (un seul gros pot) ?**

Mineurs, non numérotés sur l'image : tourelle 31,3 dessinée sur le mur du haut (posée juste dessous) ; tourelle 5,27
à cheval sur deux cases ; murs extérieurs parfois peints sur 2 carreaux (gardés tels quels) ; murs du labyrinthe
(lignes 3-13) lus case par case sur une peinture imprécise ; la zone en bas à droite est dans l'ombre de la photo
(salle relue à l'œil, couleurs automatiques fausses).

## Réponses de Diego (20/12/2026)

- Doutes 1 et 3 : **A**, les carrés bleus entre marron et blanc sont des **échelles** (-1 ↔ 1) ; la proposition est confirmée.
- Doute 3 : réglé par la réponse précédente (salle du bas à droite à l'étage 1, échelle derrière la porte jaune 38,33-35).
- Doute 2 : **A**, la tache bleue est l'entrée du trou ; on tombe dans la salle marron de droite (arrivée -1 40,22 gardée).
- Doute 4 / question 13 : **A**, les deux portes jaunes (-1 15,12 devant le roi et -1 38,33-35) s'ouvrent quand **tous les scorpions du sous-sol** sont vaincus (le calcul actuel de check_level, une seule salle de 842 cases, est donc le bon).
- Doute 5 : **A**, une **porte noire** (grande clé) devant la salle du roi scorpion. Ordre : petite clé → cadenas → grande clé → porte noire → roi (la porte jaune 15,12 reste sur le chemin, cf. doute 4).
- Doutes 7 et 8 : **A**, les 7 portes noires contre un mur (50,26 ; 50,28 ; 39,30 ; 1,37 ; 13,37 ; 23,37 ; 23,28) ouvrent chacune une **petite cachette** (niche d'une case derrière le mur) avec un **trésor** (pièces, cœur, bombes… choisi par l'équipe). Elles s'ouvrent avec la grande clé.
- Doutes 6, 9, 10, 11, 12 : **A, tout est bon** (couloir porte violette → porte noire ; grande clé dans la niche derrière le cadenas ; passage bleu entouré de 4 pièges ; petite clé et morceau de cœur posés au sol ; rectangle rouge = deux pots).
- Roi scorpion, attaques (20/12/2026) : **A**, en alternance : **queue** = 3 gouttes de poison en éventail ; **pinces** = il fonce vers le héros en ligne droite.
- Capsule du Docteur L : **A**, dans une **cachette à grande clé** de la salle blanche de droite (porte noire 50,26).

## Installé dans le jeu (20/12/2026, builder, étapes 5-6)

`data/palais-2/` = ce brouillon + les réponses ci-dessus : porte noire -1 19,12 devant la salle du roi ; les 7 portes
noires sont posées dans le mur (une case plus loin que sur la photo) avec une cachette d'une case derrière (2 lignes
ajoutées en bas : hauteur 41) ; trou réduit à 2x2 (49-50,16-17) ; trésors des cachettes : capsule du Docteur L (52,26),
cœur entier, bombes, cœur, pièce. **`data/palais-2/` est maintenant la référence** : `master.txt` et `split.py` ne
connaissent pas ces changements (ne pas recopier le brouillon par-dessus). Détails : `docs/ARCHITECTURE.md`,
« Fait (20/12/2026) : étapes 5 et 6 ».
