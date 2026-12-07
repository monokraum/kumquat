# Tasks

## 1. Références

- [ ] 1.1 Retirer le studio de `references/generate.mjs` avec ses imports inutilisés et supprimer `references/studio-eclaire.glb`. Vérifier que `npm run generate --prefix references` réussit et ne modifie pas les GLB de calibration et du canyon (`git status`).
- [ ] 1.2 Retirer la section Studio éclairé de `references/README.md` et vérifier qu’elle ne cite plus le studio.

## 2. Application et documentation

- [ ] 2.1 Retirer le libellé `studio-eclaire` de `src/scenes.ts` et la mention du studio de `README.md`. Vérifier avec `npm run build` et `git grep -i studio`.

## 3. Vérification dans l’application

- [ ] 3.1 Vérifier dans Chromium avec WebGPU que le sélecteur propose seulement la Scène de calibration et le Canyon stylisé, que les deux se chargent dans la Vue reprojetée et la Scène 3D, et que la console ne montre aucune erreur.

## Workflow follow-up

- Archiver le changement après revue et synchroniser les specs delta.
