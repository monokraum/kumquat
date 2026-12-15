# Scènes de référence

Les fichiers GLB contiennent leurs géométries et matériaux. Le repère est en mètres, avec **+Y vers le haut** et **−Z vers l’avant**. L’origine est le point de vue nominal.

## Calibration

`reference-scene.glb` contient les panneaux de calibration et deux objets à des distances différentes. Deux lumières directionnelles éclairent l’octaèdre. Les panneaux utilisent des matériaux non éclairés pour garder leurs couleurs de référence.

Chaque panneau possède un réticule central, un coin coloré et une série de marques qui permettent de repérer une face permutée ou inversée.

| Nœud GLB | Position (x, y, z) en m | Vérification |
| --- | --- | --- |
| `axis_negative_z_front` | (0, 0, −8) | Visée centrale |
| `axis_positive_x_right` | (8, 0, 0) | Droite |
| `axis_positive_z_back_seam` | (0, 0, 8) | Raccord arrière pour une longitude `atan2(x, -z)` |
| `axis_negative_x_left` | (−8, 0, 0) | Gauche |
| `axis_positive_y_up` | (0, 8, 0) | Pôle supérieur |
| `axis_negative_y_down` | (0, −8, 0) | Pôle inférieur |
| `cubemap_edge_positive_x_negative_z` | (6, 0, −6) | Jonction des faces +X et −Z |
| `near_box` | (−0,62 ; −0,43 ; −2,5) | Objet proche pour observer la parallaxe |
| `far_octahedron` | (2,4 ; −0,85 ; −10) | Objet lointain pour observer la parallaxe |

## Canyon stylisé

`canyon-stylise.glb` représente un terrain carré de 112 × 112 m. Au centre, le sol est à environ 1,65 m sous le point de vue nominal. Des empilements de grès, du sable et des buissons bas occupent le bassin, avec des falaises à distance. Le générateur Three.js `stylized-canyon.mjs` construit les facettes et leurs couleurs par code.

## Terrain désert

`terrain-desert.glb` est la scène chargée au démarrage. C’est un terrain d’environ 100 × 100 m modelé et éclairé dans Blender. Son matériau non éclairé (`KHR_materials_unlit`) porte une texture de 4096 × 4096 px où l’éclairage et les ombres sont cuits. Le fichier ne contient pas de lumière. Au centre, le sol est à 1,65 m sous le point de vue nominal.

Le fichier provient du projet Blender du terrain. Il est exporté par `terrain_glb/terrain_glb.py` sous le nom `terrain_desert.glb`, puis copié ici sous le nom `terrain-desert.glb`. Les commandes ci-dessous ne le régénèrent pas.

## Ossau vu d’hélicoptère

`ossau-helicoptere.glb` montre le pic du Midi d’Ossau (Pyrénées) depuis un hélicoptère, sur toute la sphère de visée. Le relief vient du MNT LiDAR HD de l’IGN et, hors de sa couverture (Espagne), du SRTM3 diffusé par l’IGN : citer « Source : IGN » en cas de publication.

- **Point de vue** : l’origine est à 1 km au-dessus du sol, aux 40 % du trajet entre le centre du lac de Bious-Artigues et le sommet. L’hélicoptère est à environ 2680 m d’altitude, à 1,8 km du sommet à l’horizontale. −Z vise le sommet à l’horizontale.
- **Relief** : seul le relief visible depuis ce point est exporté, sur le tour complet et jusqu’à 8,5 km. C’est une grille polaire dont le pas grossit avec la distance, d’environ 8 m par kilomètre. Les zones cachées par les crêtes n’ont pas de relief : la vue **Scène 3D** montre donc un relief troué.
- **Horizon** : au-delà de la zone à 2 m de `quince` (8 × 6,5 km), le rendu utilise quatre grilles centrées sur le point de vue, de 4 m (jusqu’à 6 km, pour le relief proche vu vers l’arrière), 12, 40 et 120 m de maille, jusqu’à 120 km, avec la courbure de la Terre. Ce relief lointain n’est pas maillé : il est peint sur le dôme de ciel.
- **Couleurs** : un panorama Cycles de la scène Blender d’origine, pris depuis le point de vue sur toute la sphère (8192 × 4096 px), est projeté sur le relief et sur un dôme de ciel de 9 km de rayon. Le matériau est non éclairé et le fichier ne contient pas de lumière. La texture ne vaut que pour ce point de vue.

Le relief de l’horizon se télécharge une fois, avec le Python du système (numpy et Pillow), depuis le service WMS-Raster de la Géoplateforme. Il va dans `references/ossau/donnees/`, qui n’est pas versionné :

```sh
python3 references/ossau/telecharge_horizon.py
```

Le script `ossau/ossau_helicoptere.py` produit ensuite le fichier à partir du pipeline de l’Ossau du projet `quince` (`quince/ossau/construit_ossau.py`), dont les données IGN doivent être téléchargées au préalable. Il lit `quince` sans rien y écrire. Depuis la racine de Kumquat, avec Blender 5.2 (environ 3 minutes sur une RTX 3050) :

```sh
blender -b --factory-startup --python references/ossau/ossau_helicoptere.py
```

L’option `--essai` produit une version rapide (panorama de 2048 px). Les options `--fraction`, `--hauteur`, `--pas`, `--largeur` et `--maille-rendu` règlent le point de vue, la finesse du relief et celle du panorama. Le script affiche la position de l’hélicoptère, le nombre de triangles et le poids du GLB.

## Régénérer les GLB

Exécuter les commandes suivantes depuis la racine du projet sur le poste de développement. Elles régénèrent la calibration et le canyon.

```sh
npm ci --prefix references
npm run generate --prefix references
```

Un GLB autonome ajouté à ce dossier apparaît dans le sélecteur après la prochaine génération du livrable avec `npm run package`.
