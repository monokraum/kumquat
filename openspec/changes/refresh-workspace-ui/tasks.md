# Tasks

## 1. Carte de projection

- [ ] 1.1 Reprendre le commit `6d3ab6b` de `codex/projection-saturation-map` sans `openspec/changes/add-projection-saturation-map/`, puis résoudre les conflits avec `main`. Vérifier avec `npm run check` et contrôler les valeurs de densité au centre et aux coins d’une face de cubemap ainsi qu’aux pôles équirectangulaires.
- [ ] 1.2 Retirer les Repères d’angle (`projectionAngleCircles`, `showAngleCircles`, case à cocher, styles). Ajouter le contrôle segmenté de l’œil et les boutons « Champ caméra » et « Densité de pixels » de la maquette. Vérifier dans le navigateur que masquer le contour garde le glissement actif, que la densité s’active et se désactive avec sa légende, et que `git grep -i "repères d’angle" src index.html` ne trouve plus rien.
- [ ] 1.3 Mettre à jour la section Carte du README : densité, Champ caméra, retrait des Repères d’angle et étape 8 du parcours. Vérifier qu’aucune mention des Repères d’angle ne subsiste.

## 2. Menu de scène

- [ ] 2.1 Remplacer le registre de `src/scenes.ts` par les récents de session : nom de fichier, taille, source intégrée ou `File`, ordre des derniers chargements. Vérifier avec `npm run check`.
- [ ] 2.2 Construire le cartouche et le menu de la maquette (Ouvrir un fichier .glb…, Récents, coche, tailles), y brancher l’import par fichier et par glisser-déposer, et retirer le `<select>` et le bouton « Ouvrir un GLB ». Vérifier avec Playwright :
  - l’ouverture d’un GLB l’ajoute coché en tête des Récents ;
  - le retour à une entrée récente fonctionne ;
  - un rechargement ne laisse que les GLB intégrés ;
  - la navigation au clavier et Échap fonctionnent ;
  - un fichier invalide laisse la scène et la coche inchangées.
- [ ] 2.3 Mettre à jour le README (ouverture des scènes, Récents, noms de fichiers) et vérifier qu’il ne cite plus « Ouvrir un GLB » ni le sélecteur de références.

## 3. Temps de calcul GPU

- [ ] 3.1 Retirer la case à cocher, rendre la mesure permanente et ajouter le panneau de la maquette :
  - « En direct », la durée et le budget avec sa fréquence ;
  - la jauge ;
  - la moyenne et le maximum sur 30 mesures par contexte ;
  - l’estimation de la fréquence de l’écran.

  Vérifier avec Playwright que la valeur, la moyenne et le maximum évoluent quand la visée change, qu’ils repartent de zéro quand la projection change, et que la jauge ne dépasse pas sa largeur.
- [ ] 3.2 Mettre à jour le paragraphe du README sur la mesure GPU et vérifier qu’il ne mentionne plus « Recadrage + warping » ni la case à cocher.

## 4. Scène 3D

- [ ] 4.1 Supprimer le mode Depuis le centre (`src/scene-walk-controls.ts`, `setWalking`, bouton et aide clavier) et passer la barre d’aide au format de la maquette. Vérifier avec `npm run build` et `git grep -niE "walk|Depuis le centre" src index.html`.
- [ ] 4.2 Ajouter les traits verticaux des repères des yeux, renforcer le remplissage des volumes et passer le fond et la grille aux tons neutres. Comparer visuellement une capture Playwright à `.assets/A · Scène 3D@2x(1).png`.
- [ ] 4.3 Mettre à jour le README : description de la Scène 3D, étapes 6 et 9 du parcours (le canyon s’explore depuis la Vue reprojetée). Vérifier qu’il ne mentionne plus Depuis le centre, ZQSD ni WASD.

## 5. Finitions et vérification

- [ ] 5.1 Appliquer les finitions de la maquette : icône du bouton Centrer, badge WebGPU, texte d’aide, espacements et bordures des panneaux. Comparer des captures Playwright à 1440 × 900 avec les deux maquettes, et vérifier qu’aucune page ne défile à 1280 × 720.
- [ ] 5.2 Générer le livrable avec `npm run package` et l’ouvrir depuis `file://` avec Playwright et WebGPU. Vérifier :
  - le chargement de `reference-scene.glb` puis de `canyon-stylise.glb` depuis les Récents ;
  - l’import d’un GLB ;
  - la densité et la mesure GPU ;
  - l’absence d’erreur dans la console.

## Workflow follow-up

- Supprimer la branche `codex/projection-saturation-map` une fois ce changement fusionné, si l’utilisateur le confirme.
- Archiver le changement après revue et synchroniser les specs delta.
