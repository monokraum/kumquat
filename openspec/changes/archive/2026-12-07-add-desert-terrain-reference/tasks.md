# Tasks

## 1. Terrain désert

- [x] 1.1 Copier `terrain_desert.glb` dans `references/terrain-desert.glb` et vérifier qu’il est autonome (aucune URI externe), qu’il ne contient pas de lumière et que le sol est à environ −1,65 m sous l’origine.
- [x] 1.2 Faire de `terrain-desert.glb` la scène par défaut dans `src/scenes.ts`. Vérifier avec `npm run build`.
- [x] 1.3 Documenter le terrain et sa régénération dans `references/README.md`. Mettre à jour le README du projet : scène de démarrage, calibration à choisir au début du parcours de vérification, section Chromium Snap. Vérifier que la documentation ne présente plus la calibration comme scène de démarrage.

## 2. Vérification

- [x] 2.1 Vérifier avec Playwright et WebGPU, sur le serveur de dev puis sur le livrable `npm run package` ouvert depuis `file://` :
  - le terrain s’ouvre au lancement, et le cartouche affiche `terrain-desert.glb` ;
  - les Récents listent les trois scènes intégrées ;
  - les trames montrent le terrain dans les quatre directions ;
  - la calibration et le canyon se chargent depuis les Récents ;
  - la console ne montre aucune erreur.

## Workflow follow-up

- Archiver le changement, synchroniser les specs delta et fusionner dans `main`.
