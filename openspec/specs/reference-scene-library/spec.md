# reference-scene-library Specification

## Purpose
Fournir plusieurs scènes GLB intégrées pour tester la géométrie et l’éclairage des rendus reprojetés.

## Requirements

### Requirement: Scènes incluses dans le livrable

Le projet SHALL stocker ses scènes intégrées dans `references/`. Le livrable SHALL contenir ces GLB autonomes et les proposer dans les Récents du menu de scène, sous leur nom de fichier. Le terrain désert `terrain-desert.glb` SHALL être chargé au démarrage.

#### Scenario: Choix hors ligne

- **WHEN** le livrable hors ligne est lancé et l’utilisateur choisit le Canyon stylisé
- **THEN** les vues du canyon remplacent celles du terrain désert sans requête externe.

#### Scenario: Scènes proposées

- **WHEN** l’utilisateur ouvre le menu de scène avant tout import
- **THEN** les Récents proposent `terrain-desert.glb` coché, puis `canyon-stylise.glb`, `ossau-helicoptere.glb` et `reference-scene.glb`, avec leur taille et sans Studio éclairé.

### Requirement: Éclairage intégré aux GLB

La capture de projection SHALL utiliser les lumières intégrées au GLB. Les repères de calibration conservent leurs matériaux non éclairés. Un GLB dépourvu de lumière reçoit un éclairage par défaut.

#### Scenario: Comparaison des matériaux éclairés

- **WHEN** la scène de calibration est chargée
- **THEN** les matériaux éclairés montrent le relief produit par les lumières du fichier dans les vues reprojetées des deux yeux.

#### Scenario: Import d’un GLB sans lumière

- **WHEN** un utilisateur importe un GLB autonome composé de matériaux éclairés et dépourvu de lumières
- **THEN** le rendu utilise l’éclairage par défaut de l’application.
