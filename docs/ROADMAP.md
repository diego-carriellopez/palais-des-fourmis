# Feuille de route

Chaque étape doit laisser le jeu jouable. On les fait dans l'ordre.

## Étape 0 : prendre en main

- Copier le dossier sur le Raspberry Pi, lancer `tools/serve.sh`, jouer depuis la tablette. Voir `docs/PI_SETUP.md`.
- Faire un premier commit Git pour pouvoir revenir en arrière.

## Étape 1 : nouveau format de niveau (faite le 19/12/2026)

Le format v1 ne gère qu'un seul plan et peu d'objets. Il faut un format lisible et modifiable à la main :

- un fichier texte par étage, un caractère par case, avec une légende (comme sur la carte) ;
- une liste d'objets avec leur contenu (pot, coffre, porte, clé, ennemi qui lâche un objet) ;
- des liens entre étages (escalier, échelle) ;
- un outil `tools/` qui vérifie le niveau : tout est atteignable, chaque porte a sa clé, chaque clé est atteignable avant sa porte.

Pourquoi un texte : Diego peut corriger une case à l'oral, et Claude Code la change sans refaire une conversion de photo.

## Étape 2 : lire la carte v2 (faite le 19/12/2026 : `data/palais-1/`, voir `docs/TRANSCRIPTION.md`)

- Recalibrer la grille sur `docs/carte-v2.jpg` (voir `tools/legacy-photo-to-level/`).
- Produire un premier niveau et le comparer à la photo, étage par étage.
- Corriger à la main avec Diego les cases douteuses.
- Répondre aux questions ouvertes de `docs/GAME_DESIGN.md`.

## Étape 3 : ennemis et boss (faite le 19/12/2026 ; difficulté jugée équilibrée par Diego)

- Trois tailles de fourmis : 2, 3 et 5 coups d'épée, 1 cœur de dégâts.
- Reine : pond des fourmis. Roi : crache du feu (reine 9 coups, roi 10).
- Butin : pièce, cœur, bombe, flèche, bijou.

## Étape 4 : clés, portes et coffres (faite le 19/12/2026, vérifiée sur palais-1)

- Petite clé et porte rouge, grande clé et porte noire.
- Contenu de chaque pot et coffre selon la carte.
- Morceaux de cœur et cœur entier.

## Étape 5 : blocs déplaçables, échelles, étages (faite le 19/12/2026, vérifiée sur palais-1 ; salle piège en bas à gauche de l'étage 1 à régler avec Diego)

Notes : un bloc vert se pousse en marchant contre lui 0,3 s ; il reste où on l'a mis, mais les blocs d'une salle
reviennent à leur place quand on quitte la salle ou l'étage, ou tout de suite si le héros se retrouve enfermé
sans issue (recherche automatique, bornée). Les cachettes sont calculées : sol qu'on n'atteint qu'en cassant un `s`.

- Blocs à pousser (puzzle). Ils arrêtent les rayons des tourelles.
- Passages secrets `s` : une bombe casse le mur (cachette de l'orbe à l'étage -1, cachette derrière les « < < » à l'étage 1).
- Les cachettes ne se voient pas tant que le passage n'est pas ouvert.
- Échelles et escaliers entre étages, nom de l'étage affiché : -1, RC, 1, 2.
- Tapis et décor.

## Étape 6 : interface (construite le 20/12/2026, à valider par le reviewer puis sur la tablette)

Notes (choix de Diego du 19-20/12/2026, `GAME_DESIGN.md` section 9) : salles visitées (une salle = sol relié sans
porte, escalier ni échelle ; visitée = le héros y est passé), mini-carte toujours visible sous les étiquettes du HUD
(c'est aussi le bouton « Carte »), écran Carte en pause (bouton Carte, touche M, bouton du haut de la manette ;
onglets -1 / RC / 1 / 2 aux couleurs de la légende ; points sur les coffres et les portes encore fermés des salles
visitées (rouges à clé, violettes refermées) ; Start ferme la carte et ouvre la pause ; choisir un objet dans la pause relance le jeu ; « Tu n'es pas encore allé à cet étage »), menu des objets dans la pause (bombe, arc s'il est trouvé,
éclat ; le bouton « changer d'objet » reste), magie qui se remplit seule jusqu'à la moitié seulement (repère sur la
barre), les potions au-delà. Pas de boomerang, marteau, livre, bouteille ni grappin : pas encore décidés (table
`ITEMS` prête). Tests : `tools/test_input.py`, section 5.

- Sélecteur d'étage (-1, RC, 1, 2) avec une vue de la carte par étage : fait (écran Carte + mini-carte).
- Fin du palais : prendre le bijou du boss téléporte le joueur à l'entrée : fait (étape 3-5).
- Compteurs de flèches, bombes et pièces comme sur le dessin du héros.
- Objet sélectionné, barre de magie, potion de magie à ramasser : fait ; menu des objets en pause et recharge seule jusqu'à la moitié ajoutés.
- Écran de fin avec le bijou.

## Étape 7 : finitions

- Sauvegarde de la partie dans le navigateur : construite le 20/12/2026 (choix A + C de Diego), à valider par le reviewer
  puis sur la tablette. Sauvegarde automatique (localStorage, une par palais) de toute la progression ; écran titre
  CONTINUER / NOUVELLE PARTIE (avec confirmation) ; 2 points de sauvegarde, l'entrée et `1 17,3` juste avant la porte de
  la reine (ligne `sauvegarde` de `objets.txt`, image `/aide/sauvegarde-reine.png`, case à valider par Diego) ; après une
  mort ou CONTINUER, on repart du dernier point touché, la reine encore vivante repart avec tous ses points de vie ;
  la fin du palais reste acquise. Détails : `docs/ARCHITECTURE.md`, « Sauvegarde ». Tests : `tools/test_input.py`,
  section 6 ; `tools/test_level.py` (lignes `sauvegarde` fautives). Sprite du point de sauvegarde fait par l'artiste le
  20/12/2026 (sceau rond à gemme cyan, allumé sur le point de reprise, `/aide/point-sauvegarde.png`).
- Sons et musique : construits le 20/12/2026 (choix C de Diego), à valider par le reviewer puis à l'oreille sur la
  tablette. Tout synthétisé en WebAudio (aucun fichier) : bruitages, airs du titre, des étages (cave à l'étage -1), du
  boss et fanfare de fin ; réglage Son tout / sans musique / muet (touche N, bouton du HUD, bouton de la pause),
  mémorisé. Aperçus : `/aide/sons.html`. Détails : `docs/DIRECTION_ARTISTIQUE.md` section 6, `docs/ARCHITECTURE.md`
  « Son et musique ». Tests : `tools/test_input.py`, section 7.
- Test automatique sur le Pi (parcours complet en navigateur sans écran), si Chromium est disponible.

## Plus tard

- Deuxième palais : commencé le 19/12/2026, voir « Palais 2 » ci-dessous.
- Éditeur de niveau dans le navigateur.

## Palais 2 : le monde méchant (commencé le 19/12/2026)

Décisions de Diego : `docs/GAME_DESIGN.md` section 10. Dessins : `docs/palais-2/`.

- P2.1 Comprendre : le conteur lit la carte et le héros robot ; questions à Diego une par une.
- P2.2 Concevoir : l'architecte propose comment avoir plusieurs héros (capacités propres) et plusieurs palais dans le même moteur.
- P2.3 Héros robot : tir de petites boules, boule chargée, boule composée (capsule du Docteur L).
- P2.4 Transcrire la carte en `data/palais-2/` et la vérifier. **Fait le 20/12/2026** (builder, étape 6 de l'architecte, à relire par le reviewer) : `data/palais-2/` = le brouillon + réponses de Diego (porte noire devant le roi, 7 cachettes à trésor, capsule en 52,26, trou 2x2) ; `check_level` : 0 erreur.
- P2.5 Petits scorpions (3 coups) et roi scorpion (50 coups). **Fait le 20/12/2026** (builder, étape 5 de l'architecte, à relire par le reviewer) : scorpions vert et rose, roi scorpion (queue / pinces), pièges, portes jaunes, trou, objets au sol ; L-1 et Bonnet-Vert peuvent finir le palais 2. Détails : `docs/ARCHITECTURE.md`, « Fait (20/12/2026) : étapes 5 et 6 ».
- P2 étapes 1-2 de l'architecte (`docs/ARCHITECTURE.md`, « Palais 2 ») : faites le 20/12/2026. Plusieurs palais dans le même jeu (`?palais=2`, salle de test provisoire dans `data/palais-2/`), fiche héros `HEROES`/`ARMES` (Bonnet-Vert inchangé), plafond de vie à 20 cœurs dans les deux palais.
- P2 étapes 3-4 de l'architecte : faites le 20/12/2026 (builder, à relire par le reviewer). **P2.3 en cours** : bouton d'attaque tenu dans la couche `input` (tactile, manette, clavier) ; L-1 jouable avec `?heros=l-1` (10 cœurs, pas de bouclier, bombes et éclat, canon : petite boule, boule chargée 3 dégâts qui traverse les fourmis, boule composée en éventail après la capsule du Docteur L) ; sprites de L-1 et des boules PROVISOIRES (artiste) ; capsule posée dans la salle de test provisoire (place à valider). Reste : écran de choix du héros (étape 7), niveau de charge intermédiaire, place de la capsule dans la vraie carte.
- P2 étapes 5-6 de l'architecte : faites le 20/12/2026 (builder). La salle de test est gardée dans `data/essai-p2/` (`?palais=essai`, pour `tools/test_input.py`), ce n'est pas un palais jouable. Reste : écran de choix du palais et du héros, progression des bijoux d'un palais à l'autre (étape 7), essais du palais 2 (10 essais), sprites et sons à valider sur la tablette.
- P2 étape 7 de l'architecte : faite le 20/12/2026 (builder, à relire par le reviewer). Écran de choix (page sans paramètre : JOUER / NOUVELLE PARTIE → choix du palais, avec son bijou gagné ou non → choix du héros, sprite et une ligne de capacités → rechargement en `?palais=&heros=`) ; une URL directe saute le choix (bouton AUTRE PALAIS sur son titre) ; CONTINUER de la page sans paramètre reprend le dernier couple joué. Palais 2 : 10 essais près des cœurs (mort = un essai de moins, à 0 « Plus d'essais ! » et le palais 2 recommence, sauvegarde effacée) et 10 cœurs au départ pour tous les héros. Bijoux gagnés gardés entre palais (`palais-progres`), écran de fin « N bijou(x) sur 3 » réel. Visuel du choix et du compteur PROVISOIRE (artiste). Reste : sprites et sons à valider sur la tablette. Corrections de la relecture des étapes 5-6 : porte violette 1 45,20 qui enfermait le héros (ne se referme plus sur une salle sans ennemi, palais 2 seulement), texte de fin avec le vrai nombre de bijoux, 2 points de sauvegarde au palais 2 (-1 40,23 et -1 18,12).
