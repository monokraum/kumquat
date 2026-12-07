# Proposal

## Why

La scène Studio éclairé ne sert plus aux essais de projection. La scène de calibration couvre les repères et l’éclairage intégré au GLB, et le Canyon stylisé couvre l’exploration à 360°. Retirer le studio allège le sélecteur, le livrable et le générateur de références.

## What Changes

- **BREAKING** Retirer `studio-eclaire.glb` de `references/` et du livrable. Le sélecteur ne propose plus que la Scène de calibration et le Canyon stylisé.
- Retirer la construction du studio du générateur de références et son libellé de l’application.
- Réécrire les scénarios qui utilisaient le studio comme exemple de scène intégrée ou éclairée.
- Mettre à jour le README du projet et celui des références.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities

- `reference-scene-library` : les scénarios de choix hors ligne et d’éclairage s’appuient sur le canyon et la calibration, et le sélecteur ne propose que ces deux scènes.
- `offline-launch` : le chargement depuis un fichier local se vérifie avec le Canyon stylisé.

## Impact

- Références : `references/studio-eclaire.glb` (149 Ko) supprimé et `references/generate.mjs` réduit à la calibration et au canyon. Les GLB restants sont régénérés à l’identique.
- Application : `src/scenes.ts` (libellé `studio-eclaire`). Le sélecteur découvre les GLB de `references/`, la suppression du fichier suffit donc à retirer l’entrée.
- Documentation : `README.md`, `references/README.md`.
