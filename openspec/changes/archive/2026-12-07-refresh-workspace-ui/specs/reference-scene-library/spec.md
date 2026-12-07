# Spec Delta

## MODIFIED Requirements

### Requirement: Scènes incluses dans le livrable

Le projet SHALL stocker ses scènes intégrées dans `references/`. Le livrable SHALL contenir ces GLB autonomes et les proposer dans les Récents du menu de scène, sous leur nom de fichier. La scène de calibration SHALL être chargée au démarrage.

#### Scenario: Choix hors ligne

- **WHEN** le livrable hors ligne est lancé et l’utilisateur choisit le Canyon stylisé
- **THEN** les vues du canyon remplacent celles de la calibration sans requête externe.

#### Scenario: Scènes proposées

- **WHEN** l’utilisateur ouvre le menu de scène avant tout import
- **THEN** les Récents proposent `reference-scene.glb` et `canyon-stylise.glb` avec leur taille, sans Studio éclairé.
