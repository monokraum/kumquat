# Proposal

## Why

L’onglet Rendu direct ne sert plus au travail sur les projections. Il ajoute un troisième onglet, un rendu de référence suréchantillonné par œil et une branche spécifique dans le pipeline et la mise en page. Le retirer simplifie l’outil autour de la Vue reprojetée et de la Scène 3D.

## What Changes

- **BREAKING** Supprimer l’onglet Rendu direct. L’espace de travail ne propose plus que la Vue reprojetée et la Scène 3D.
- Supprimer le rendu direct suréchantillonné (quatre échantillons par pixel) des deux yeux et son état d’affichage dédié.
- Réécrire les exigences de comparaison qui prenaient le rendu direct comme référence. Les vues reprojetées doivent maintenant correspondre à la ligne de visée et à la caméra d’analyse communes.
- Mettre à jour le README : onglets, parcours de vérification et mention des quatre échantillons par pixel.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities

- `fullscreen-scene-workspace` : deux onglets au lieu de trois. Les repères de la Scène 3D reprennent les réglages de la Vue reprojetée.
- `cubemap-comparison` : la cubemap n’est plus comparée à un rendu direct.
- `equirectangular-comparison` : le scénario du raccord ne fait plus référence aux vues directes.
- `stereographic-comparison` : l’alignement se vérifie sur la ligne de visée et non plus sur le rendu direct.
- `advanced-projection-comparison` : la caméra, la visée et le cadrage sont ceux des autres projections.
- `stylized-canyon-reference` : le canyon se charge dans la Vue reprojetée et la Scène 3D.
- `reference-scene-library` : l’éclairage intégré au GLB ne concerne plus que la capture de projection.

## Impact

- Interface : `index.html` (onglet), `src/main.ts` (vue `direct`, libellés), `src/style.css` (règles `body[data-view="direct"]`).
- Rendu : `src/pipeline.ts` (vue `direct`, cibles de référence 3200 × 2048 par œil, composite direct) et `src/camera.ts` (`createReferenceCamera`, utilisé seulement par le rendu direct).
- La mémoire GPU des deux cibles de référence est libérée. La Vue reprojetée, la carte de projection, la mesure GPU et la Scène 3D ne changent pas.
- Documentation : `README.md`.
