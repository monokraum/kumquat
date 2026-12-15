# Proposal

## Why

Kumquat doit montrer le relief de montagne tel qu’un pilote le voit depuis un hélicoptère, à plusieurs kilomètres des parois. Le pic du Midi d’Ossau est déjà modélisé dans Blender à partir du LiDAR HD de l’IGN. Il n’existe cependant qu’en Geometry Nodes avec un matériau procédural Cycles, que le format GLB ne transporte pas. De plus, la capture actuelle place son plan proche à 1 cm : à 6 km, deux surfaces doivent être séparées d’environ 200 m pour être départagées, et les crêtes lointaines se mélangeraient.

## What Changes

- Ajouter `references/ossau-helicoptere.glb`. Le point de vue est un hélicoptère à 1 km au-dessus du sol, entre le lac de Bious-Artigues et la face nord, avec le sommet droit devant.
- Ne garder que le relief visible depuis ce point sur le demi-tour avant (±90° autour du sommet), avec une maille qui grossit avec la distance.
- Porter les couleurs par une texture projetée depuis le point de vue. Cette texture est un rendu panoramique Cycles de la scène Blender d’origine, appliqué sur un matériau non éclairé. Un dôme de ciel lointain couvre le demi-tour avant.
- Ajouter le script Blender qui produit ce GLB à partir du pipeline `quince/ossau`.
- Calculer le plan proche de la capture à partir de la géométrie la plus proche du point de vue, à chaque chargement de scène. Les scènes proches (calibration, désert) gardent un plan proche de l’ordre du centimètre à quelques décimètres, et l’Ossau obtient plusieurs centaines de mètres.
- Documenter la scène, sa régénération et la mention « Source : IGN ».

## Capabilities

### New Capabilities

- `ossau-helicopter-reference` : la scène de l’Ossau vue d’hélicoptère, son point de vue, sa découpe, sa texture et son script de production.
- `capture-depth-range` : l’étendue de profondeur de la capture des projections, adaptée à la scène chargée.

### Modified Capabilities

- `reference-scene-library` : `ossau-helicoptere.glb` figure parmi les scènes proposées dans les Récents.

## Impact

- Application : `src/pipeline.ts` et un nouveau module de calcul du plan proche.
- Références : `references/ossau-helicoptere.glb` (cible inférieure à 30 Mo) et le script `references/ossau/ossau_helicoptere.py`.
- Dépendance de production : Blender 5.2 et le dossier `quince/ossau` avec ses données IGN téléchargées. Le livrable n’en dépend pas.
- Livrable : le GLB est intégré en base64, ce qui grossit le script d’environ 1,33 fois sa taille.
- Dépôt : un binaire de plus dans l’historique Git.
- Documentation : `README.md`, `references/README.md`.
