# capture-depth-range Specification

## Purpose
Adapter l’étendue de profondeur de la capture des projections à la scène chargée, pour départager les surfaces lointaines sans couper les objets proches.

## Requirements

### Requirement: Plan proche adapté à la scène

À chaque chargement de scène, la capture des projections SHALL placer son plan proche à partir de la distance entre le point de vue et la géométrie la plus proche, en tenant compte du décalage des yeux. Le plan proche SHALL rester d’au moins 1 cm et ne SHALL couper aucune surface de la scène. Le plan lointain SHALL rester à 10 km.

#### Scenario: Relief lointain départagé

- **WHEN** la scène de l’Ossau est chargée
- **THEN** les crêtes situées à plusieurs kilomètres s’affichent sans mélange ni scintillement entre surfaces voisines en profondeur.

#### Scenario: Objets proches conservés

- **WHEN** la scène de calibration ou le terrain désert est chargé
- **THEN** l’objet proche de la calibration et le sol sous le point de vue restent entièrement visibles.
