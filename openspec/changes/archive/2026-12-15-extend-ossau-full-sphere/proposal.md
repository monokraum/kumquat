# Proposal

## Why

Dans la scène de l’Ossau, on ne peut regarder que le demi-tour avant : le panorama, le relief et le dôme s’arrêtent à ±90° du sommet et à 45° au-dessus de l’horizon. L’utilisateur veut tourner la tête dans toutes les directions, voir le relief tout autour et le ciel jusqu’au zénith. Derrière l’hélicoptère, la zone IGN de `quince/ossau` s’arrête à environ 2 km. Avec elle seule, une bande vide de 25° à 35° resterait sous l’horizon.

## What Changes

- Le panorama Cycles couvre toute la sphère (360° × 180°).
- Le dôme de ciel couvre toute la sphère.
- Le relief maillé couvre le tour complet jusqu’à 8,5 km du point de vue.
- Au-delà de la zone IGN à 2 m, le relief vient de quatre grilles plus larges, centrées sur le point de vue :
  - le MNT LiDAR HD de l’IGN là où il existe ;
  - le SRTM3 diffusé par l’IGN ailleurs (Espagne).
- La courbure de la Terre est prise en compte pour le rendu de l’horizon.
- Le relief au-delà de 8,5 km et jusqu’à 120 km n’est pas maillé : il est peint sur le dôme par le panorama.
- Un nouveau script `references/ossau/telecharge_horizon.py` télécharge ces grilles dans un dossier non versionné de ce dépôt. `quince` n’est que lu, jamais modifié.
- **BREAKING** (scène) : le scénario « Demi-tour arrière vide » disparaît. Vers l’arrière, on voit maintenant la vallée d’Ossau.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities

- `ossau-helicopter-reference` :
  - la scène couvre toute la sphère de visée ;
  - le relief n’est plus limité au demi-tour avant ;
  - le relief lointain vient d’une zone élargie ;
  - le dôme et la texture couvrent toute la sphère.

## Impact

- Références :
  - `references/ossau/ossau_helicoptere.py` (tour complet, relief composite, panorama 8192 × 4096, pas du relief porté de 6 à 8 mrad) ;
  - nouveau `references/ossau/telecharge_horizon.py` ;
  - `references/ossau-helicoptere.glb` régénéré, sous la limite de 30 Mo.
- Dépôt : `.gitignore` ignore `references/ossau/donnees/`.
- Application : aucun changement de code. La texture de 8192 px tient dans la limite WebGPU par défaut (`maxTextureDimension2D` = 8192).
- Production : accès réseau au service WMS-Raster de la Géoplateforme IGN, une seule fois.
- Livrable : le GLB plus lourd grossit le livrable hors ligne d’environ 1,33 fois sa hausse de taille.
- Documentation : `README.md`, `references/README.md`.
