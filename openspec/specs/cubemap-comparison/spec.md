# cubemap-comparison Specification

## Purpose
Charger un GLB local, piloter la visée et comparer les rendus.

## Requirements

### Requirement: Comparaison cubemap

L’outil SHALL afficher pour chaque œil une vue reprojetée depuis une cubemap de la scène chargée. Cette vue SHALL utiliser la ligne de visée commune et les paramètres de la caméra d’analyse. L’outil SHALL ne pas produire de rendu direct suréchantillonné de référence.

#### Scenario: Vérification avec le livrable du MVP

- **WHEN** la scène de référence est chargée et plusieurs orientations sont sélectionnées
- **THEN** les repères visibles sont cadrés selon la ligne de visée dans les deux yeux, depuis le point de vue de chaque œil.
