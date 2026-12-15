# Design

## Context

- `quince/ossau/construit_ossau.py` construit la scène Blender du pic : relief en Geometry Nodes lu dans une image EXR (maille 2 m au rendu), matériau procédural « Montagne », matériau « Eau », ciel physique. Le repère Blender est en mètres, X vers l’est, Y vers le nord, Z l’altitude, avec l’origine à la verticale du sommet. Les données IGN (`donnees/relief_2m.npy`) ne sont pas versionnées.
- La zone couvre 8 × 6,5 km. Le relief à 2 m compte 13 millions de sommets.
- Kumquat capture la scène une seule fois par scène et par écart interoculaire, avec une caméra de 90° placée sur chaque œil (`src/pipeline.ts`). Les faces font 1024 px : un pixel couvre 1,5 m à 1 km.
- La caméra de capture a aujourd’hui un plan proche de 1 cm et un plan lointain de 10 km.
- Le terrain désert a établi la forme d’une référence Blender : GLB non éclairé, origine au point de vue, +Y vers le haut et −Z vers l’avant.

## Goals / Non-Goals

**Goals:**

- Une scène de l’Ossau qui reproduise, depuis le point de vue, le rendu Cycles de la scène d’origine.
- Un GLB du même ordre de poids que le terrain désert.
- Un script reproductible qui réutilise le pipeline `quince/ossau` sans le modifier.
- Une capture qui départage les surfaces lointaines sans dégrader les scènes proches.

**Non-Goals:**

- Un relief exact vu depuis un autre point que l’hélicoptère. La texture ne vaut que pour ce point de vue.
- Le demi-tour arrière et le relief hors de la zone IGN téléchargée.
- Un plan lointain adapté à la scène.
- Changer la scène chargée au démarrage.

## Decisions

### Point de vue

Le point est pris aux 40 % du segment qui va du centre du lac de Bious-Artigues au sommet. Le sol y est à 1687 m et l’hélicoptère à 2687 m, à 1,8 km du sommet à l’horizontale. La direction avant est la direction horizontale vers le sommet. Le script calcule ce point à partir de `relief_2m.json` et l’affiche.

### Maillage polaire autour du point de vue

Le relief exporté est une grille polaire centrée sur la verticale du point de vue. L’angle va de −90° à +90° autour de la direction du sommet, avec un pas constant `k` (6 mrad par défaut). Le rayon avance de `k` fois la distance 3D estimée, ce qui donne un pas d’environ 6 m par kilomètre, soit environ 4 pixels de capture. Un sommet central ferme l’éventail sous l’hélicoptère.

Cette grille est régulière en lignes et colonnes, donc sans fissure entre des niveaux de détail différents. Les altitudes sont lues dans `relief_2m.npy` par interpolation bilinéaire.

Alternatives écartées :

- Une grille cartésienne décimée par un modificateur. Le contrôle de la densité selon la distance est moins direct.
- Un maillage de profondeur construit rayon par rayon depuis le point de vue. Il crée des voiles entre les crêtes et le fond, visibles dans la vue Scène 3D.

### Découpe au visible

Pour chaque sommet, le script marche le long du segment qui le relie au point de vue sur le relief à 2 m. Le sommet est visible si aucun point du relief ne dépasse ce segment de plus de 2 m. La visibilité est ensuite élargie de deux cellules dans la grille, et un triangle est gardé si l’un de ses sommets est marqué visible. Les sommets hors de la zone IGN sont retirés.

### Texture panoramique

Une caméra panoramique équirectangulaire Cycles est placée au point de vue, dans la scène construite par `construit_ossau.py`. Sa longitude va de −90° à +90° et sa latitude de −90° à +45°. Le rendu fait 4096 × 3072 px et sort en JPEG avec la transformation de vue de la scène (AgX).

Un essai a établi la convention : avec la caméra tournée de 90° autour de X, l’image a sa longitude croissante vers la droite et sa latitude vers le haut. Chaque sommet reçoit donc les coordonnées `u = (lon + 90°) / 180°` et `v = (lat + 90°) / 135°`, calculées dans la direction qui va du point de vue au sommet.

Le soleil reprend la règle de l’orbite validée : 80° à droite de la caméra et 28° au-dessus de l’horizon.

Alternative écartée : une cuisson Cycles sur le maillage exporté. Le matériau procédural dépend d’attributs calculés par les Geometry Nodes, et une projection vue de dessus étirerait la face nord.

### Dôme de ciel

Une calotte de sphère de 9 km de rayon, tournée vers l’intérieur, couvre les mêmes longitudes et latitudes que le panorama, avec la même texture. Elle reste devant le plan lointain de 10 km et derrière tout le relief, qui ne dépasse pas 6 km.

### Matériau et export

Le matériau branche l’image directement sur la sortie, ce qui fait produire à l’exporteur glTF un matériau `KHR_materials_unlit`, comme pour le désert. L’export ne garde ni normales ni lumières.

### Plan proche de la capture

Un module calcule la distance minimale entre l’origine et les triangles des maillages visibles de la scène, dans le repère du monde. La capture utilise :

`near = clamp((d − 0,1 m) / 2 ; 1 cm ; 1 km)`

0,1 m couvre le décalage maximal d’un œil, pour un écart interoculaire de 200 mm. La moitié de la distance restante garde une marge. Le calcul a lieu une fois par scène, quand la capture change de scène. Le plan lointain reste à 10 km.

Ordres de grandeur, pour un tampon de profondeur de 24 bits : l’écart minimal départagé vaut environ `z² / (near × 2²⁴)`. Pour l’Ossau, le plan proche est d’environ 400 m et l’écart à 6 km d’environ 5 mm. Pour la calibration (objet proche à 2,3 m), le plan proche est d’environ 1 m. Pour le désert (sol à 1,65 m), il est d’environ 0,7 m.

## Risks / Trade-offs

- [La texture est figée pour un seul point] → Accepté : Kumquat ne déplace pas le point de vue. Les écarts dus au décalage des yeux (±0,1 m à plus de 800 m) sont invisibles.
- [La vue Scène 3D montre un relief troué] → Accepté. Les parties cachées depuis l’hélicoptère n’ont pas de relief.
- [Le rendu Cycles en maille de 2 m demande beaucoup de mémoire] → Le script prend la maille de rendu en option (`--maille-rendu`). Il faut repasser à 4 m si la carte graphique sature.
- [Le calcul du plan proche parcourt tous les triangles au chargement] → Il a lieu une seule fois par scène. Son temps est mesuré sur le désert (525 000 triangles).
- [Un liseré au bord des crêtes] → La silhouette géométrique et celle de la texture peuvent différer d’une cellule de maille (environ 0,3°). Le pas `k` est une option du script.
