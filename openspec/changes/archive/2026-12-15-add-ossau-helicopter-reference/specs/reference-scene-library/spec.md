## MODIFIED Requirements

### Requirement: Scènes incluses dans le livrable

Le projet SHALL stocker ses scènes intégrées dans `references/`. Le livrable SHALL contenir ces GLB autonomes et les proposer dans les Récents du menu de scène, sous leur nom de fichier. Le terrain désert `terrain-desert.glb` SHALL être chargé au démarrage.

#### Scenario: Choix hors ligne

- **WHEN** le livrable hors ligne est lancé et l’utilisateur choisit le Canyon stylisé
- **THEN** les vues du canyon remplacent celles du terrain désert sans requête externe.

#### Scenario: Scènes proposées

- **WHEN** l’utilisateur ouvre le menu de scène avant tout import
- **THEN** les Récents proposent `terrain-desert.glb` coché, puis `canyon-stylise.glb`, `ossau-helicoptere.glb` et `reference-scene.glb`, avec leur taille et sans Studio éclairé.
