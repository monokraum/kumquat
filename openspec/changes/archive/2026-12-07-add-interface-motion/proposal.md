# Proposal

## Why

Les commandes de l’interface changent d’état sans transition : le survol d’un bouton ne donne qu’un changement de couleur instantané, et les surlignages de sélection sautent d’une option à l’autre. Des animations courtes rendent le survol plus perceptible et montrent d’où vient la sélection et où elle va.

## What Changes

- Ajouter une transition courte au survol des boutons et des commandes : onglets, cartouche de scène, entrées du menu, Centrer, Champ caméra, Densité de pixels, plein écran, Recentrer et options Œil gauche / Œil droit.
- Remplacer les fonds de sélection fixes des onglets (Vue reprojetée / Scène 3D) et du choix de l’œil par un indicateur unique par groupe, qui glisse vers l’option choisie à la souris comme au clavier.
- Respecter la préférence système de réduction des animations : changements immédiats, sans glissement.

## Capabilities

### New Capabilities

- `interface-motion` : les retours animés de l’interface au survol et à la sélection, et la réduction des animations.

### Modified Capabilities

Aucune.

## Impact

- `src/style.css` : transitions, indicateurs de sélection, `prefers-reduced-motion`.
- Nouveau module `src/selection-indicator.ts`, branché dans `src/main.ts`.
- `index.html` : un élément indicateur dans la barre d’onglets et dans le choix de l’œil.
- Aucun effet sur le rendu WebGPU ni sur la mesure GPU.
