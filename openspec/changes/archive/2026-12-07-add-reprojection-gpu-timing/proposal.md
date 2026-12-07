# Proposal

## Why

Une mesure intégrée permet de comparer le coût du recadrage et du warping quand la ligne de visée ou la projection change.

## What Changes

- Ajouter une mesure activable dans la Vue reprojetée.
- Afficher en millisecondes le temps GPU cumulé pour les deux trames à la résolution native.

## Capabilities

### New Capabilities

### Modified Capabilities

- `stereo-frames` couvre la mesure de la passe de reprojection stéréo.

## Impact

Le rendu obtient les horodatages WebGPU quand le navigateur les expose. La mesure est disponible dans le livrable hors ligne.
