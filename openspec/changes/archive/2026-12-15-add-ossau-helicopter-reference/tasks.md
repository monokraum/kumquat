# Tasks

## 1. Plan proche de la capture

- [x] 1.1 Ajouter un module qui calcule la distance minimale entre l’origine et les triangles visibles d’une scène, et le plan proche qui en découle.
- [x] 1.2 Appliquer ce plan proche à la caméra de capture de `src/pipeline.ts` à chaque changement de scène.
- [x] 1.3 Mesurer le temps de calcul sur le terrain désert et vérifier les plans proches obtenus pour la calibration, le désert et le canyon.

## 2. Script d’export de l’Ossau

- [x] 2.1 Écrire `references/ossau/ossau_helicoptere.py` : construire la scène avec `construit_ossau.py`, calculer le point de vue et la direction du sommet.
- [x] 2.2 Construire la grille polaire, la découper au visible et calculer les coordonnées de texture panoramiques.
- [x] 2.3 Rendre le panorama Cycles depuis le point de vue, ajouter le dôme de ciel et exporter le GLB non éclairé.

## 3. Scène dans Kumquat

- [x] 3.1 Produire `references/ossau-helicoptere.glb` et vérifier son poids, ses triangles et son extension `KHR_materials_unlit`.
- [x] 3.2 Vérifier avec WebGPU : sommet droit devant, relief continu sur le demi-tour avant, fond à l’arrière, crêtes lointaines nettes.
- [x] 3.3 Vérifier que la calibration et le désert s’affichent comme avant, et que l’Ossau figure dans les Récents.

## 4. Documentation et livrable

- [x] 4.1 Documenter la scène, sa régénération et la mention « Source : IGN » dans `references/README.md` et `README.md`.
- [x] 4.2 Lancer `npm run check` et `npm run package`, puis vérifier le livrable hors ligne.
