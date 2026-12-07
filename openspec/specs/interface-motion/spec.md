# interface-motion Specification

## Purpose
Rendre perceptibles les changements d’état de l’interface par des animations courtes au survol et à la sélection, sans gêner les personnes sensibles au mouvement.

## Requirements

### Requirement: Retour animé au survol

Les boutons et commandes de l’interface SHALL passer progressivement à leur apparence de survol en 120 à 200 ms, puis y revenir de la même façon. Cela concerne les onglets, le cartouche de scène, les entrées du menu de scène, Centrer, Champ caméra, Densité de pixels, le plein écran, Recentrer et les options du choix de l’œil. Une commande désactivée SHALL ne pas réagir au survol.

#### Scenario: Survol d’un bouton

- **WHEN** le pointeur entre sur le bouton Champ caméra puis en sort
- **THEN** sa couleur et son fond passent progressivement à l’état de survol, puis reviennent à l’état initial.

#### Scenario: Bouton désactivé

- **WHEN** le pointeur survole le bouton Densité de pixels alors qu’aucune scène n’est chargée
- **THEN** son apparence ne change pas.

### Requirement: Indicateur de sélection animé

La barre d’onglets et le choix de l’œil SHALL marquer l’option sélectionnée par un indicateur unique. Lors d’un changement de sélection à la souris ou au clavier, l’indicateur SHALL glisser de l’ancienne option vers la nouvelle en 180 à 300 ms, en adoptant sa largeur. Au premier affichage d’un groupe et lors d’un redimensionnement, l’indicateur SHALL se placer sur l’option sélectionnée sans glisser.

#### Scenario: Changement d’onglet

- **WHEN** l’utilisateur passe de Vue reprojetée à Scène 3D
- **THEN** la boîte blanche glisse de Vue reprojetée vers Scène 3D et prend la largeur de cet onglet
- **AND** les couleurs des deux libellés s’inversent pendant le mouvement.

#### Scenario: Choix de l’œil

- **WHEN** l’utilisateur choisit Œil droit puis Œil gauche, à la souris ou avec les flèches du clavier
- **THEN** le surlignage glisse à chaque fois vers l’œil choisi.

#### Scenario: Retour dans la Vue reprojetée

- **WHEN** l’utilisateur revient dans la Vue reprojetée après avoir changé d’œil depuis la Scène 3D, ou après un redimensionnement de la fenêtre
- **THEN** le surlignage apparaît directement sous l’œil sélectionné, sans glisser depuis une autre position.

### Requirement: Réduction des animations

Lorsque le système demande de réduire les animations (`prefers-reduced-motion: reduce`), les retours de survol et les indicateurs de sélection SHALL changer d’état immédiatement.

#### Scenario: Animations réduites

- **WHEN** la préférence de réduction des animations est active et que l’utilisateur change d’onglet
- **THEN** la boîte blanche apparaît directement sous le nouvel onglet, sans glissement.
