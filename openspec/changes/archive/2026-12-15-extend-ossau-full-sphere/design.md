# Design

## Context

`references/ossau/ossau_helicoptere.py` (voir l’archive `2026-12-15-add-ossau-helicopter-reference`) produit aujourd’hui :

- un panorama Cycles de 4096 × 3072 px, de −90° à +90° en longitude et de −90° à +45° en latitude ;
- une grille polaire de ±90° autour du sommet ;
- un dôme de 9 km de rayon, sur les mêmes angles que le panorama.

Le relief vient de `quince/ossau/donnees/relief_2m.npy`, qui couvre 8 × 6,5 km autour du sommet. Depuis l’hélicoptère, cette zone s’arrête à 1,9 km vers l’arrière (nord-nord-ouest).

La caméra de capture de Kumquat a un plan lointain de 10 km et un plan proche calculé sur la scène.

Le service WMS-Raster de la Géoplateforme propose trois couches utiles :

| Couche | Couverture | Valeur sans donnée |
| --- | --- | --- |
| `ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES` (RGE ALTI) | France entière, comblé en paliers près de la frontière | −99999 |
| `IGNF_LIDAR-HD_MNT_…` | France, avec des trous au nord-ouest | −9999 |
| `ELEVATION.ELEVATIONGRIDCOVERAGE.SRTM3` | Partout, y compris l’Espagne | aucune |

Ces trois couches sont lissées par le serveur, sans marches. Aux bords des zones sans donnée, le rééchantillonnage mélange des valeurs valides et des valeurs sans donnée.

## Goals / Non-Goals

**Goals:**

- Une sphère complète, sans fond visible, et un horizon fermé par du relief réel.
- Rester sous 30 Mo et dans les limites WebGPU par défaut.
- Ne rien écrire dans `quince`.

**Non-Goals:**

- Mailler le relief au-delà de 8,5 km : à cette distance, la parallaxe d’un œil (0,1 m) est très inférieure au pixel.
- Une brume ou une perspective atmosphérique, que la scène d’origine n’a pas.
- Les lacs hors de la zone à 2 m : ils sont rendus comme du terrain.

## Decisions

### Données de l’horizon : quatre grilles centrées sur le point de vue

`telecharge_horizon.py` utilise le Python du système avec numpy et Pillow, comme le script de quince. Il calcule le point de vue à partir de `relief_2m.json` (lecture seule) et télécharge quatre grilles carrées, chacune centrée sur ce point :

| Grille | Demi-côté | Maille | Pixel vu à la limite intérieure |
| --- | --- | --- | --- |
| très proche | 6 km | 4 m | — |
| proche | 12 km | 12 m | 0,11° à 6 km |
| moyenne | 40 km | 40 m | 0,19° à 12 km |
| lointaine | 120 km | 120 m | 0,17° à 40 km |

Chaque grille est demandée deux fois : en MNT LiDAR HD et en SRTM3. Le script les combine ainsi :

- un pixel du LiDAR HD est valide entre −100 m et 5000 m ;
- le masque valide est érodé de 3 px pour écarter les pixels mélangés au bord ;
- le masque est flouté sur 6 px pour fondre la frontière ;
- `z = srtm + (lidar − srtm) × poids`.

Les dalles brutes sont gardées dans `references/ossau/donnees/brut/`, pour ne pas les retélécharger.

Le résultat va dans `references/ossau/donnees/horizon.npz`, avec l’emprise et la maille de chaque grille. Ce dossier est ignoré par Git.

Le RGE ALTI était le premier choix, parce qu’il couvre toute la France sans trou. Un essai l’a écarté : près de la frontière, il est comblé côté espagnol par une donnée grossière en paliers, avec un bourrelet le long de la frontière. Le LiDAR HD s’arrête net à la frontière, et ses quelques trous côté français prennent le SRTM, dont la précision suffit à ces distances.

Alternative écartée : Copernicus GLO-30. Il couvre aussi l’Espagne, mais il faut lire un GeoTIFF COG en EPSG:4326, sans GDAL ni tifffile sur la machine.

### Rendu Cycles : quatre objets de relief supplémentaires

Chaque grille devient un objet construit avec le groupe Geometry Nodes de `construit_ossau` (`objet_relief`), que le script importe sans le modifier. L’image est une EXR écrite dans le dossier temporaire :

- R contient l’altitude ;
- G et B valent 0 : pas d’eau.

La maille de rendu de chaque objet vaut la maille de sa grille, pour que les falaises, les éboulis et les creux viennent du même matériau « Montagne ».

La grille de 4 m a été ajoutée après un premier essai : à 12 m, le relief vu vers l’arrière entre 2 et 5 km paraissait mou, sans ravines ni falaises (12 m vus à 3 km font 0,23°, soit 5 pixels du panorama). À 4 m, il reprend un aspect proche de la zone à 2 m.

Les grilles se recouvrent. Là où une grille plus fine existe (emprise rétrécie d’une maille), l’altitude d’une grille plus grossière est remplacée par le minimum de la grille fine sur la cellule, moins 2 m. Elle passe ainsi sous la grille fine et reste cachée. À la frontière, l’écart se limite à quelques mètres, vus à plus de 2 km.

La courbure de la Terre est appliquée aux quatre grilles : `chute = 0,87 × d² / (2 × 6 371 km)`, où d est la distance horizontale au point de vue et 0,87 tient compte de la réfraction. La chute vaut 2,5 m à 6 km et 680 m à 100 km. La grille à 2 m de quince n’en reçoit pas : sa chute ne dépasse pas 3 m.

La caméra panoramique couvre de −180° à +180° en longitude et de −90° à +90° en latitude. Son `clip_end` passe à 300 km. Le rendu par défaut fait 8192 × 4096 px : sa densité, 22,8 px par degré, reste celle de la version actuelle.

### Relief maillé pour Kumquat

Un relief composite répond à l’altitude en un point : la grille à 2 m si le point y est, sinon la grille de l’horizon la plus fine qui le contient, sans courbure. La texture est projetée depuis le point de vue, donc une petite erreur de forme ne déplace pas les couleurs.

La grille polaire couvre de −180° à +180°. Son pas passe de 6 à 8 mrad, soit environ 5 pixels de capture : la texture étant projetée depuis l’œil, la finesse du maillage ne change pas l’image, et le GLB passe d’environ 21 Mo (estimé à partir d’un essai à 6 mrad) à 13,6 Mo. La première et la dernière colonne coïncident, ce qui évite un triangle à cheval sur le raccord. Les rayons s’arrêtent à 8,5 km à l’horizontale, donc à moins de 8,7 km en 3D, devant le dôme à 9 km et le plan lointain de 10 km.

Pour la visibilité, le pas de marche vaut `max(2 m, 0,002 × d)`. La tolérance reste de 2 m.

### Coordonnées de texture par coin

Les coordonnées de texture sont calculées par coin de triangle, plus par sommet :

- dans chaque triangle, une longitude qui s’écarte de plus d’un demi-tour de celle du premier coin est décalée d’un tour ;
- un coin sur l’axe vertical (sommet central du relief, pôles du dôme) prend la longitude moyenne des autres coins.

L’image est échantillonnée en répétition horizontale. L’exporteur glTF applique la même répétition aux deux axes ; le script corrige ensuite le GLB pour garder `REPEAT` en largeur et passer à `CLAMP_TO_EDGE` en hauteur. Sinon, le filtrage mêle le haut et le bas du panorama : un essai montrait une tache de ciel au nadir et un point de sol au zénith.

### Dôme

Une sphère complète de 9 km de rayon, maillée tous les 5°, avec les faces tournées vers l’intérieur. Les triangles plats aux deux pôles sont retirés.

## Risks / Trade-offs

- [Mémoire GPU] : le rendu ajoute environ 21 millions de sommets aux 13 millions de la grille à 2 m. Sur une RTX 3050 de 8 Go, le pic mesuré est de 7,3 Go, affichage compris. → Si la mémoire sature sur une autre carte, passer la maille de rendu de la grille quince à 4 m (`--maille-rendu`) ou réduire l’emprise de la grille à 4 m.
- [Poids du GLB] : le maillage double à peu près et la texture quadruple. → Mesurer. Si le GLB dépasse 30 Mo, augmenter `--pas` ou baisser la qualité JPEG.
- [Liseré à la frontière franco-espagnole] : les deux sources diffèrent de quelques dizaines de mètres. → Le poids flouté fond la transition ; à plus de 5 km, l’écart reste sous le pixel.
- [Terrain sans perspective atmosphérique] : les plaines lointaines paraissent nettes. → Accepté, comme dans la scène d’origine.
- [Service IGN indisponible] → Le script garde le fichier téléchargé et ne le refait pas s’il existe déjà (`--force` pour recommencer).

## Migration Plan

Régénérer le GLB, remplacer l’ancien et recompiler le livrable hors ligne. Pour revenir en arrière, il suffit de restaurer l’ancien GLB : aucun code de l’application ne change.
