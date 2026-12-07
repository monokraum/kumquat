# Design

## Context

La vue `direct` traverse les couches de l’application :

- dans `index.html`, l’onglet `tab-direct` partage le panneau `stereo-panel` avec la Vue reprojetée ;
- dans `src/main.ts`, le type `WorkspaceView` combine `StereoView` (`'reprojected' | 'direct'`) et `'scene'`, et `showView` change le libellé `.view-kind` selon la vue ;
- dans `src/pipeline.ts`, chaque œil réserve une cible `reference` de 3200 × 2048. Une caméra `createReferenceCamera` y rend la scène, avec un cache sur la scène, l’écart et la visée. Le composite `direct` moyenne 2 × 2 texels ;
- dans `src/style.css`, quatre règles `body[data-view="direct"]` masquent l’indice de carte et la mesure GPU et réduisent la hauteur de la paire stéréo.

Les autres projections et la mesure GPU utilisent `createComposite(projection)` et ne dépendent pas de la cible de référence.

## Goals / Non-Goals

**Goals:**

- Retirer tout le code et toute la mémoire GPU propres au rendu direct, sans changer le rendu de la Vue reprojetée.
- Garder les identifiants et la structure DOM de la Vue reprojetée (`stereo-panel`, `tab-reprojected`, `view-kind`) pour limiter le changement.

**Non-Goals:**

- Ne pas renommer les capacités `*-comparison` ni les exigences existantes.
- Ne pas remplacer le rendu direct par une autre référence visuelle.

## Decisions

- **Réduire `StereoView` à une seule valeur ou le supprimer.** Le pipeline n’a plus de choix de vue : `draw` capture la projection et compose toujours la reprojection. `RenderSettings.view` est retiré, et `main.ts` utilise `type WorkspaceView = 'reprojected' | 'scene'`. Garder `StereoView = 'reprojected'` laisserait un type qui ne sert plus.
- **Supprimer `createReferenceCamera` de `camera.ts`.** Seul le rendu direct l’utilise. Les volumes de visée de la Scène 3D s’appuient sur `IMAGE` et `imageBorderRays`, qui restent.
- **`createComposite` ne prend plus que des `Projection`.** La branche `textureLoad`/`ivec2` disparaît, et les imports TSL inutilisés avec elle. `tsc --noEmit` signale ceux qui restent.
- **Libellé `.view-kind` fixe.** Le texte « Vue reprojetée » est déjà écrit dans `index.html`. `showView` cesse de le réécrire.
- **Les conditions `view !== 'reprojected'` deviennent `view === 'scene'`** quand les deux sont équivalentes (masquage de la carte, sélecteur de projection). Avec deux vues, cela supprime l’état intermédiaire où le panneau stéréo est visible sans la carte.

## Risks / Trade-offs

- [La validation visuelle perd sa référence suréchantillonnée] → Le parcours du README vérifie les projections entre elles, la continuité aux raccords et la cohérence avec la Scène 3D. Le rendu direct reste dans l’historique Git s’il faut le restaurer.
- [La disposition de la paire stéréo était ajustée pour le mode direct] → Les règles CSS concernées ne s’appliquent qu’à `data-view="direct"`. Les retirer ne modifie pas la mise en page de la Vue reprojetée, ce que confirme une vérification visuelle avant et après.
