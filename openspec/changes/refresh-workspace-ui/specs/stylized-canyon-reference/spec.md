# Spec Delta

## MODIFIED Requirements

### Requirement: Terrain de canyon stylisé

Le projet SHALL fournir une scène Canyon stylisé générée avec Three.js et sélectionnable hors ligne. Elle SHALL représenter un terrain carré compact, avec des blocs de grès stratifiés, du relief et de la végétation clairsemée. L’origine SHALL offrir un point de vue dégagé à hauteur d’œil sur le terrain.

#### Scenario: Exploration des quatre directions

- **WHEN** l’utilisateur choisit Canyon stylisé et oriente la ligne de visée vers l’avant, les côtés puis l’arrière
- **THEN** les trames reprojetées montrent du terrain et des reliefs dans chacune de ces directions.

#### Scenario: Chargement dans les vues stéréo

- **WHEN** l’utilisateur sélectionne Canyon stylisé dans le livrable décompressé hors ligne
- **THEN** le canyon se charge dans la Vue reprojetée et l’onglet Scène 3D sans requête réseau.
