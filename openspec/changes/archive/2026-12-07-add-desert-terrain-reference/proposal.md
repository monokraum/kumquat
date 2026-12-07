# Proposal

## Why

Le terrain désert exporté depuis Blender offre un relief réaliste à 360° autour du point de vue, avec un éclairage cuit. Il sert mieux de scène de travail par défaut que la scène de calibration, qui reste disponible pour les vérifications géométriques.

## What Changes

- Ajouter `references/terrain-desert.glb`, une copie du `terrain_desert.glb` produit par le script Blender `terrain_glb.py`, renommée selon la convention des références.
- **BREAKING** Ouvrir `terrain-desert.glb` au lancement de l’outil au lieu de `reference-scene.glb`. La scène de calibration reste proposée dans les Récents.
- Documenter le terrain et sa régénération dans `references/README.md`, puis mettre à jour le README du projet (scène de démarrage, parcours de vérification).

## Capabilities

### New Capabilities

- `desert-terrain-reference` : le terrain désert intégré, avec son origine à hauteur d’œil et son éclairage cuit.

### Modified Capabilities

- `reference-scene-library` : le terrain désert est chargé au démarrage et figure parmi les scènes proposées.
- `offline-launch` : l’ouverture du livrable depuis un fichier local charge le terrain désert.

## Impact

- Références : `references/terrain-desert.glb` (17,7 Mo, dont une texture JPEG de 6,1 Mo).
- Application : `src/scenes.ts` (scène par défaut).
- Livrable : le GLB est intégré en base64 dans le script, qui grossit d’environ 23,6 Mo. Le premier chargement est plus long qu’avec la scène de calibration (84 Ko).
- Dépôt : un binaire de 17,7 Mo est ajouté à l’historique Git.
- Documentation : `README.md`, `references/README.md`.
