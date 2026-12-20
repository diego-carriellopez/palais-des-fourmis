# Scripts de la première conversion photo → niveau

Ces scripts ont servi à transformer la première photo (`docs/carte-v1.jpg`) en `data/level-v1.json`.
Ils sont là comme point de départ, pas comme outil prêt à l'emploi :

- ils contiennent des chemins et des réglages propres à la première photo (position de la grille, nombre de cases) ;
- ils lisent la couleur médiane de chaque case puis la classent (`classify.py`), nettoient le résultat (`post.py`) et produisent le niveau (`build.py`) ;
- pour la carte v2 il faut recalibrer la grille (nouvelle photo, légende plus riche), et corriger à la main le résultat.

Ordre d'origine : `grid.py` (modèle de grille) → `sample.py` → `classify.py` → `post.py` → `build.py`.
