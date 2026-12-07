# Design

## Context

Aujourd’hui :

- Les onglets sont des `<button role="tab">` dans `.view-tabs`, et le sélectionné porte le fond blanc `#ededf0`.
- Le choix de l’œil est un `fieldset.segmented` de boutons radio, et la `span` du radio coché porte le fond `#29292d`.
- Les états de survol changent `color`, `background` ou `border-color` sans transition. Seul le chevron du cartouche est animé.

## Goals / Non-Goals

**Goals :**

- Animer le survol de façon homogène, avec une seule durée et une seule courbe d’accélération.
- Faire glisser un indicateur entre les options, avec une largeur variable.

**Non-Goals :**

- Ne pas animer l’ouverture du menu, les panneaux, la carte ni les trames WebGPU.
- Ne pas changer la sémantique ARIA des onglets ni des boutons radio.

## Decisions

- **Variables CSS de mouvement.** `--motion-fast: 160ms` pour le survol, `--motion-slide: 240ms` pour les indicateurs, et `--ease: cubic-bezier(.2, .7, .2, 1)`. Une seule règle `@media (prefers-reduced-motion: reduce)` les ramène à `0ms`.
- **Survol en CSS seul.** Ajouter `transition` sur `color`, `background-color` et `border-color` pour les sélecteurs concernés. Les états `:hover` sont limités à `:enabled` quand une commande peut être désactivée.
- **Indicateur glissant.**
  - Chaque groupe reçoit un `<span class="selection-indicator" aria-hidden="true">` absolu, placé sous les options : le groupe est en `position: relative` et les options en `z-index: 1`.
  - Le module `selection-indicator.ts` lit `offsetLeft`, `offsetTop`, `offsetWidth` et `offsetHeight` de l’option sélectionnée. Il les applique en `transform: translate(…)`, `width` et `height`, avec transition sur `transform` et `width`.
  - Les options sélectionnées perdent leur fond : seul l’indicateur le porte. La couleur du libellé sélectionné reste en transition.
  - Les mesures `offset*` ignorent les transformations. Le calcul reste donc juste quand la barre est centrée par la grille.
- **Placement sans glissement.** Le module pose `data-instant` sur l’indicateur pendant un placement, puis le retire à l’image suivante. Ce cas couvre :
  - le premier placement ;
  - un groupe qui était masqué (largeur nulle) ;
  - un redimensionnement, détecté par un `ResizeObserver` sur le groupe.

  Le CSS coupe la transition quand `data-instant` est présent.
- **Déclenchement.**
  - Les onglets appellent `update()` dans `showView`.
  - Le choix de l’œil l’appelle sur l’événement `change`.
  - `update()` est idempotent : sans changement de cible ni de taille, il n’écrit rien.

## Risks / Trade-offs

- [Une police chargée après le premier placement change la largeur des options] → Le `ResizeObserver` du groupe replace l’indicateur, et `document.fonts.ready` déclenche une mise à jour sans glissement.
- [Le choix de l’œil désactivé en mode densité est semi-transparent] → L’indicateur suit l’opacité du `fieldset` et reste sous l’œil sélectionné.
