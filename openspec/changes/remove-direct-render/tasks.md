# Tasks

## 1. Pipeline de rendu

- [ ] 1.1 Retirer de `src/pipeline.ts` la vue `direct` : `StereoView`, `RenderSettings.view`, les cibles `reference`, la caméra et le cache direct, le composite `direct` et les imports TSL devenus inutiles. Retirer `createReferenceCamera` de `src/camera.ts`. Vérifier avec `npm run check`.

## 2. Interface et documentation

- [ ] 2.1 Supprimer l’onglet Rendu direct de `index.html`, la vue `direct` de `src/main.ts` et les règles `body[data-view="direct"]` de `src/style.css`. Vérifier que `npm run build` réussit et que `grep -rn "direct" src index.html` ne trouve plus de référence au rendu direct.
- [ ] 2.2 Mettre à jour `README.md` : introduction, liste des onglets, mention des quatre échantillons par pixel et étapes 2 et 6 du parcours de vérification. Vérifier qu’aucune mention de « Rendu direct » ne subsiste.

## 3. Vérification dans l’application

- [ ] 3.1 Lancer `npm run dev` et vérifier dans le navigateur :
  - seuls les onglets Vue reprojetée et Scène 3D sont proposés, et les flèches du clavier passent de l’un à l’autre ;
  - les cinq projections, la carte, le glissement de visée et la mesure GPU fonctionnent ;
  - l’aller-retour avec la Scène 3D conserve la visée, l’écart et la projection ;
  - la console ne montre aucune erreur.

## Workflow follow-up

- Archiver le changement après revue et synchroniser les specs delta.
