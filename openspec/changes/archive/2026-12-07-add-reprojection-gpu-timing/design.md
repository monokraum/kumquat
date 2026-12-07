# Design

## Context

Le shader de composition applique ensemble le recadrage et le warping des deux yeux à partir des textures de projection. La résolution des aperçus dépend de la fenêtre.

## Decisions

- Rejouer ce shader sur une cible hors écran de 3840 × 1080 avec deux trames de 1920 × 1080, une par œil. La cible est allouée à la première mesure.
- Activer les horodatages WebGPU de Three.js uniquement pendant cette passe. Résoudre la différence entre début et fin en asynchrone, après la préparation des textures de projection.
- Mesurer à l’activation et après un changement de projection, de source ou de visée. Garder une seule lecture d’horodatage en cours. Quand le GPU est occupé, reprendre avec la dernière visée rendue.
- Afficher la dernière mesure de la projection et de la source actives. Ignorer un résultat si la mesure a été désactivée ou si l’onglet, la projection ou la source ont changé.

## Risks / Trade-offs

- L’activation ajoute un rendu natif par mesure. Les aperçus utilisent le même chemin qu’en temps normal.
- La capacité `timestamp-query` du périphérique détermine si une durée GPU est disponible.
