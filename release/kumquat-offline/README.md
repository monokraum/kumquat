# Kumquat · Projection DAS

Kumquat compare cinq projections sphériques d’une scène GLB locale dans Edge ou Chrome.

## Lancer le livrable hors ligne

Décompresser le ZIP sur le poste cible et ouvrir `app/index.html` dans Edge ou Chrome. Le navigateur peut ouvrir ce fichier depuis son menu ou par glisser-déposer. Garder le dossier `app` entier pour que la page retrouve le script et la feuille de style. Ce mode fonctionne sans serveur local ni installation.

Pour utiliser le serveur HTTP inclus, ouvrir un terminal dans le dossier `kumquat-offline`, lancer `node launch.mjs`, puis ouvrir `http://127.0.0.1:8080`. Pour choisir un autre port, utiliser par exemple `node launch.mjs 8090`.

## Utiliser le MVP

Le terrain désert `terrain-desert.glb` s’ouvre au démarrage. La scène de calibration `reference-scene.glb` reste disponible pour les vérifications géométriques. Le cartouche en haut à gauche affiche le fichier de la scène active et ouvre le menu de scène. **Ouvrir un fichier .glb…** charge un GLB autonome, comme le dépôt d’un fichier dans la zone principale. La section **Récents** liste les GLB intégrés (`terrain-desert.glb`, `canyon-stylise.glb`, `ossau-helicoptere.glb` et `reference-scene.glb`) et les fichiers ouverts depuis le chargement de la page, avec leur taille. Ces fichiers ne sont gardés qu’en mémoire et disparaissent au rechargement. L’application utilise les lumières du fichier quand elles sont présentes.

Les onglets occupent la fenêtre sans défilement. Le bouton en haut à droite active le plein écran du navigateur.

- **Vue reprojetée** affiche la carte et le champ de vision au-dessus des deux trames par œil, gauche puis droite. La carte s’ouvre sur l’œil gauche et le sélecteur **Œil gauche / Œil droit** change l’œil affiché. **Champ caméra** affiche ou masque le contour du champ de vision. Glisser directement sur la carte règle la visée et actualise les deux trames. Régler aussi la visée au clavier ou en glissant sur une trame. Un lacet positif vise vers la droite et un tangage positif vers le haut.
- **Scène 3D** affiche la scène, les centres des deux yeux reliés au sol et leurs volumes de visée. Glisser pour orbiter, tenir Maj en glissant pour déplacer la caméra, utiliser la molette pour zoomer. **Recentrer** cadre de nouveau la scène. La caméra d’inspection est indépendante des caméras d’analyse. Pour regarder autour de l’origine, orienter la ligne de visée dans **Vue reprojetée**.

L’image active de 1600 × 1024 est centrée dans une trame de 1920 × 1080. Les aperçus conservent ce rapport d’aspect. L’écart interoculaire par défaut est de 63 mm.

Dans **Vue reprojetée**, le panneau **Temps de calcul GPU** mesure en permanence la passe de recadrage et de warping des deux trames de 1920 × 1080. La mesure se rafraîchit quand la visée ou la projection change. Cette passe rejoue la reprojection sur une cible hors écran avec les textures déjà calculées. Le panneau affiche la dernière durée, le budget d’une image à la fréquence de l’écran avec une jauge, ainsi que la moyenne et le maximum des 30 dernières mesures. Ces statistiques repartent de zéro quand la projection, la scène ou l’onglet change. La mesure dépend de la capacité WebGPU `timestamp-query`. Sans elle, le panneau indique **Indisponible**.

| Projection | Résolution par œil | Carte |
| --- | --- | --- |
| Cubemap | 6 faces de 1024 × 1024 | Croix |
| Équirectangulaire | 4096 × 2048 | Panorama |
| Cubemap équiangulaire (EAC) | 6 faces de 1024 × 1024 | Croix |
| Octaédrique | 2508 × 2508 | Carré, avec l’avant au centre et l’arrière replié aux bords |
| Stéréographique | Deux cases de 2048 × 2048 | Disques avant et arrière côte à côte |

Active **Densité de pixels** dans la carte pour comparer le nombre de pixels de texture par stéradian. L’échelle reste identique entre les cinq projections. Les teintes chaudes indiquent les zones les plus denses et la dernière couleur regroupe les valeurs à partir de deux millions de pixels par stéradian.

## Vérifier le poste cible

1. Couper l’accès réseau externe, ouvrir `app/index.html` et contrôler **WebGPU actif** et l’affichage du terrain désert. Dans `edge://gpu` ou `chrome://gpu`, vérifier que WebGPU est **Hardware accelerated**. Choisir ensuite `reference-scene.glb` dans les **Récents** pour les étapes 2 à 8.
2. Dans **Vue reprojetée**, comparer les cinq projections de face, à 45° de lacet pour la jonction de cubemap et à 90° de tangage pour le pôle.
3. Choisir **Équirectangulaire** et passer de 179° à −179° de lacet avec le tangage et le roulis à zéro. Le panneau violet arrière doit rester continu de part et d’autre du raccord.
4. Recentrer la visée et régler l’écart interoculaire à zéro. Les vues des deux yeux doivent alors coïncider. Revenir à 63 mm pour retrouver la parallaxe de l’objet proche.
5. Dans la carte de projection, sélectionner l’œil droit. Vérifier que le contour passe sur deux faces en cubemap à 45° de lacet, puis apparaît sur les deux bords du panorama à 179° en équirectangulaire.
6. Ouvrir **Scène 3D**. Tester les mouvements de caméra et le recentrage, puis revenir dans **Vue reprojetée** pour retrouver les réglages d’analyse.
7. Choisir **Cubemap équiangulaire (EAC)** et vérifier le raccord à 45° de lacet. Choisir **Octaédrique**, viser à 179° de lacet puis glisser sur la carte. Le contour arrière se répartit près des coins du carré et les deux trames suivent la visée.
8. Choisir **Stéréographique** et passer de 85° à 95° de lacet. Le contour se répartit entre les deux disques et les trames suivent le mouvement. Active **Densité de pixels** et compare la densité des disques à celle du panorama équirectangulaire près des pôles.
9. Choisir `canyon-stylise.glb` dans les **Récents**. Dans **Vue reprojetée**, viser à 0°, 90°, −90° puis 180° de lacet. Les trames doivent montrer du terrain et des reliefs dans chaque direction. Ouvrir **Scène 3D** pour retrouver les volumes de visée, puis **Recentrer**.
10. Choisir `ossau-helicoptere.glb` dans les **Récents**. Visée centrée, la face nord du pic du Midi d’Ossau occupe le centre des trames. Faire un tour complet de lacet : le relief reste continu jusqu’à l’horizon, les crêtes lointaines restent nettes, sans scintillement, et le raccord à 180° ne se voit pas. Viser à 90° de tangage pour trouver le ciel, à −90° pour le sol sous l’hélicoptère.

Si Chrome sous Linux affiche **Aucun adaptateur WebGPU**, vérifier que l’accélération graphique est activée dans `chrome://settings/system`, puis redémarrer Chrome. Consulter la ligne WebGPU et la section **Problems Detected** dans `chrome://gpu`. Le message de l’application indique à quelle étape le démarrage s’arrête.

### Chromium Snap avec NVIDIA sous Linux

Avec Chromium Snap 157.0.8103.50 et le pilote NVIDIA 580.178.04, l’application a été testée avec X11 et ANGLE sur Vulkan. Démarrer d’abord `node launch.mjs`, puis lancer Chromium depuis un second terminal avec un profil dédié.

```sh
chromium --user-data-dir="$HOME/snap/chromium/common/kumquat-webgpu" \
  --ozone-platform=x11 --use-angle=vulkan --enable-features=Vulkan \
  --disable-vulkan-surface http://127.0.0.1:8080
```

Le profil dédié permet de lancer cette instance à côté d’un Chromium déjà ouvert. Le bandeau doit afficher **WebGPU actif**, puis les vues du terrain désert doivent apparaître.

## Préparer le livrable

Sur le poste de développement, utiliser Node.js 20.19+ ou 22.12+.

```sh
npm ci
npm run package
```

Le dossier à transférer est `release/kumquat-offline`. La commande `npm run dev` lance le serveur de développement.

## Arborescence

- `src/` contient l’interface, la géométrie de caméra et les passes WebGPU.
- `scripts/` contient l’assemblage et le lanceur Node.js.
- `references/` contient les scènes GLB intégrées, le générateur et, dans `references/ossau/`, le script Blender de la scène de l’Ossau et le téléchargement du relief de son horizon. Ajouter un GLB autonome dans ce dossier, puis reconstruire le livrable pour le faire apparaître dans les Récents du menu de scène.
- `openspec/` contient les changements et les spécifications.
- `docs/architecture-native/` contient la proposition d’architecture native pour piloter le casque : une page HTML et ses deux schémas en SVG.
