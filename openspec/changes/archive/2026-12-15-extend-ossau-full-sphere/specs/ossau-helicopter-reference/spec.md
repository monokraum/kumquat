## MODIFIED Requirements

### Requirement: Relief limité au visible

Le maillage SHALL ne contenir que le relief visible depuis le point de vue, sur le tour complet et jusqu’à 8,5 km à l’horizontale, avec une marge autour des zones visibles. Son pas SHALL grossir avec la distance au point de vue, pour rester de l’ordre de quelques pixels de capture. Le relief plus lointain SHALL apparaître sur le dôme de ciel.

#### Scenario: Pas de trou dans le relief visible

- **WHEN** l’utilisateur balaie le tour complet
- **THEN** le relief est continu, sans trou laissant voir le fond entre deux crêtes.

### Requirement: Texture projetée depuis le point de vue

Les couleurs SHALL venir d’un rendu panoramique Cycles de la scène Blender d’origine, pris depuis le point de vue sur toute la sphère et appliqué par projection sur un matériau non éclairé. Un dôme de ciel SHALL couvrir toute la sphère au-delà du relief maillé. La scène SHALL ne pas contenir de lumière.

#### Scenario: Couleurs du rendu Blender

- **WHEN** la scène de l’Ossau est affichée
- **THEN** le relief, les ombres et le ciel reprennent les couleurs du rendu Cycles, sans éclairage par défaut ajouté par l’application.

## ADDED Requirements

### Requirement: Scène de l’Ossau vue d’hélicoptère sur toute la sphère

Le projet SHALL fournir `ossau-helicoptere.glb`, un GLB produit par un script Blender versionné à partir du relief IGN du pic du Midi d’Ossau. L’origine SHALL être le point de vue, 1 km au-dessus du sol, aux 40 % du trajet entre le lac de Bious-Artigues et le sommet. Le repère SHALL être en mètres, +Y vers le haut et −Z vers le sommet. La scène SHALL couvrir toute la sphère de visée.

#### Scenario: Sommet droit devant

- **WHEN** la scène de l’Ossau est chargée avec la visée centrée
- **THEN** les trames reprojetées montrent la face nord du pic au centre de l’image, avec le sommet légèrement au-dessus de l’horizon.

#### Scenario: Tour complet

- **WHEN** l’utilisateur tourne la ligne de visée sur 360° de lacet, à tangage nul
- **THEN** les trames montrent du relief jusqu’à l’horizon dans toutes les directions, sans bande vide entre le relief et le ciel, et sans raccord visible vers l’arrière.

#### Scenario: Ciel au zénith

- **WHEN** l’utilisateur vise à 90° de tangage
- **THEN** les trames montrent le ciel, continu, sans fond de scène.

### Requirement: Poids de la scène de l’Ossau

Le fichier `ossau-helicoptere.glb` SHALL peser moins de 30 Mo, être autonome et rester disponible hors ligne.

#### Scenario: Chargement hors ligne

- **WHEN** le livrable hors ligne est ouvert sans réseau et que l’utilisateur choisit `ossau-helicoptere.glb` dans les Récents
- **THEN** la scène se charge sans requête réseau.

### Requirement: Horizon au-delà de la zone LiDAR

Le rendu SHALL montrer le relief jusqu’à 120 km du point de vue. Hors de la zone LiDAR HD à 2 m, le relief SHALL venir du MNT LiDAR HD de l’IGN là où il existe et du SRTM3 ailleurs, avec la courbure de la Terre. Le script SHALL télécharger ces données dans ce dépôt, hors du suivi de version, sans rien écrire dans le dossier du pipeline de l’Ossau.

#### Scenario: Vallée vers l’arrière

- **WHEN** l’utilisateur vise à 180° de lacet, à tangage nul
- **THEN** les trames montrent la vallée et les crêtes au nord jusqu’à l’horizon.

#### Scenario: Relief espagnol

- **WHEN** l’utilisateur vise vers le sud, au-delà du sommet
- **THEN** les crêtes espagnoles apparaissent derrière l’Ossau, sans trou à la frontière.

## REMOVED Requirements

### Requirement: Scène de l’Ossau vue d’hélicoptère

**Reason**: La scène couvrait seulement le demi-tour avant, avec un scénario qui laissait voir le fond vers l’arrière. L’exigence « Scène de l’Ossau vue d’hélicoptère sur toute la sphère » la remplace, avec le même fichier, la même origine et le même repère.

**Migration**: Régénérer `ossau-helicoptere.glb` avec le script mis à jour ; aucun changement n’est demandé à l’application.
