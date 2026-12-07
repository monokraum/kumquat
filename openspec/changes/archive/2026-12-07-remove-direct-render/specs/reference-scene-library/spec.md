# Spec Delta

## MODIFIED Requirements

### Requirement: Éclairage intégré aux GLB

La capture de projection SHALL utiliser les lumières intégrées au GLB. Les repères de calibration conservent leurs matériaux non éclairés. Un GLB dépourvu de lumière reçoit un éclairage par défaut.

#### Scenario: Comparaison des matériaux éclairés

- **WHEN** le studio ou la scène de calibration est chargé
- **THEN** les matériaux éclairés montrent le relief produit par les lumières du fichier dans les vues reprojetées des deux yeux.

#### Scenario: Import d’un GLB sans lumière

- **WHEN** un utilisateur importe un GLB autonome composé de matériaux éclairés et dépourvu de lumières
- **THEN** le rendu utilise l’éclairage par défaut de l’application.
