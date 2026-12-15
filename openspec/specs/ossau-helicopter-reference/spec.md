# ossau-helicopter-reference Specification

## Purpose
Fournir le pic du Midi d’Ossau vu depuis un hélicoptère, à partir du relief LiDAR HD de l’IGN, comme scène de montagne lointaine pour les vues stéréo de Kumquat.

## Requirements

### Requirement: Scène de l’Ossau vue d’hélicoptère

Le projet SHALL fournir `ossau-helicoptere.glb`, un GLB autonome produit par un script Blender versionné à partir du relief LiDAR HD de l’IGN du pic du Midi d’Ossau. L’origine SHALL être le point de vue : 1 km au-dessus du sol, aux 40 % du trajet entre le lac de Bious-Artigues et le sommet. Le repère SHALL être en mètres, avec +Y vers le haut et −Z vers le sommet à l’horizontale. Le fichier SHALL peser moins de 30 Mo et rester disponible hors ligne.

#### Scenario: Sommet droit devant

- **WHEN** la scène de l’Ossau est chargée avec la visée centrée
- **THEN** les trames reprojetées montrent la face nord du pic au centre de l’image, avec le sommet légèrement au-dessus de l’horizon.

#### Scenario: Demi-tour arrière vide

- **WHEN** l’utilisateur tourne la ligne de visée vers l’arrière, à plus de 90° du sommet
- **THEN** les trames montrent le fond de la scène, sans relief.

### Requirement: Relief limité au visible

Le maillage SHALL ne contenir que le relief visible depuis le point de vue sur le demi-tour avant, avec une marge autour des zones visibles. Son pas SHALL grossir avec la distance au point de vue, pour rester de l’ordre de quelques pixels de capture.

#### Scenario: Pas de trou dans le relief visible

- **WHEN** l’utilisateur balaie le demi-tour avant
- **THEN** le relief est continu, sans trou laissant voir le fond entre deux crêtes.

### Requirement: Texture projetée depuis le point de vue

Les couleurs SHALL venir d’un rendu panoramique Cycles de la scène Blender d’origine, pris depuis le point de vue et appliqué par projection sur un matériau non éclairé. Un dôme de ciel SHALL couvrir le demi-tour avant au-delà du relief. La scène SHALL ne pas contenir de lumière.

#### Scenario: Couleurs du rendu Blender

- **WHEN** la scène de l’Ossau est affichée
- **THEN** le relief, les ombres et le ciel reprennent les couleurs du rendu Cycles, sans éclairage par défaut ajouté par l’application.
