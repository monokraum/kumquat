# Proposal

## Why

Les maquettes « A · Vue reprojetée » et « A · Scène 3D » redessinent l’espace de travail. La scène et ses imports sont regroupés dans un seul menu, la mesure GPU devient un indicateur permanent, la carte offre les commandes d’affichage dont l’analyse a besoin, et la Scène 3D se concentre sur la vue globale. Ces maquettes sont stockées localement dans `.assets/`, que Git ignore.

## What Changes

- **Sélecteur de scène** : le cartouche affiche le nom de fichier de la scène active avec un chevron. Son menu propose « Ouvrir un fichier .glb… » puis une section « Récents » qui liste les GLB intégrés et ceux ouverts pendant la session, avec leur taille et une coche sur la scène active. **BREAKING** Le bouton « Ouvrir un GLB » séparé et le libellé « Scène de référence » disparaissent.
- **Temps de calcul GPU** : la passe de recadrage et de warping est toujours mesurée, ce qui supprime la case à cocher. Le panneau affiche la dernière valeur, le budget d’une image à la fréquence de l’écran, une jauge, ainsi que la moyenne et le maximum des dernières mesures.
- **Carte de projection** :
  - Un contrôle segmenté choisit l’œil.
  - Le bouton « Champ caméra » affiche ou masque le contour du champ de vision.
  - Le bouton « Densité de pixels » affiche la carte de densité angulaire de la branche `codex/projection-saturation-map`, qui est reprise et adaptée.
  - **BREAKING** L’option « Repères d’angle » est supprimée.
- **Scène 3D** : **BREAKING** le mode « Depuis le centre » (exploration à l’origine au clavier) est supprimé. La barre d’aide n’affiche plus que Recentrer et les gestes d’orbite. Les repères des yeux sont reliés au sol et les volumes de visée sont plus lisibles.
- **Finitions** :
  - « Centrer » reçoit une icône de viseur.
  - Le badge WebGPU passe à la nouvelle présentation.
  - L’aide devient « Glisser dans les vues pour orienter la ligne de visée ».

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities

- `fullscreen-scene-workspace` :
  - Le cartouche devient un menu de scène avec ses Récents.
  - La Scène 3D ne garde que la vue globale. L’exigence « Exploration depuis le centre » est retirée.
- `projection-fov-preview` :
  - Le contour du champ de vision peut être masqué.
  - L’exigence « Carte de densité angulaire » est ajoutée.
  - L’exigence « Repères de comparaison des angles » est retirée.
- `stereo-frames` : la mesure GPU devient permanente et affiche son budget et ses statistiques.
- `reference-scene-library` : le sélecteur présente les scènes intégrées par nom de fichier.
- `stylized-canyon-reference` : l’exploration des quatre directions passe par la ligne de visée, puisque le mode Depuis le centre est retiré.

## Impact

- Interface : `index.html`, `src/style.css` et `src/main.ts` (menu de scène, panneau GPU, commandes de la carte, barre d’aide de la Scène 3D).
- Carte : `src/projection-view.ts`, plus `src/projection-density.ts` repris du commit `6d3ab6b`. Les cercles de `src/projection-footprint.ts` sont retirés.
- Scène 3D : `src/scene-explorer.ts`. `src/scene-walk-controls.ts` est supprimé.
- Scènes : `src/scenes.ts` (libellés par nom de fichier, tailles, imports de la session).
- Documentation : `README.md`.
- La branche `codex/projection-saturation-map` devient inutile une fois ce changement fusionné. Son dossier OpenSpec `add-projection-saturation-map` n’est pas repris, et son exigence est intégrée ici.
