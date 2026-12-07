# desert-terrain-reference Specification

## Purpose
Fournir un terrain désert réaliste, modelé et éclairé dans Blender, comme scène de travail par défaut des vues stéréo de Kumquat.

## Requirements

### Requirement: Terrain désert intégré

Le projet SHALL fournir `terrain-desert.glb`, un GLB autonome exporté depuis Blender, avec un terrain d’environ 100 × 100 m et un matériau non éclairé portant l’éclairage cuit. L’origine SHALL se trouver à environ 1,65 m au-dessus du sol, avec +Y vers le haut et −Z vers l’avant. La scène SHALL être disponible hors ligne.

#### Scenario: Point de vue à hauteur d’œil

- **WHEN** le terrain désert est chargé avec la visée centrée
- **THEN** les trames reprojetées montrent le sol sous l’horizon et le relief au loin, sans que l’origine traverse le terrain.

#### Scenario: Tour d’horizon

- **WHEN** l’utilisateur oriente la ligne de visée vers l’avant, les côtés puis l’arrière
- **THEN** les trames montrent du terrain éclairé dans chacune de ces directions.

#### Scenario: Éclairage cuit conservé

- **WHEN** le terrain désert est affiché
- **THEN** ses couleurs et ses ombres viennent de la texture cuite, sans éclairage par défaut ajouté par l’application.
