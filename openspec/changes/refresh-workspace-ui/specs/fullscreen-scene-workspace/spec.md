# Spec Delta

## MODIFIED Requirements

### Requirement: Vues par onglets dans la fenêtre

L’application SHALL occuper la fenêtre sans défilement, proposer les onglets Vue reprojetée et Scène 3D et ouvrir la Vue reprojetée par défaut. Elle SHALL ne proposer aucun onglet de rendu direct. Le menu de scène et le diagnostic WebGPU SHALL être accessibles depuis chaque onglet. Le contrôle plein écran SHALL utiliser le mode du navigateur lorsqu’il est disponible.

#### Scenario: Affichage des deux branches stéréo

- **WHEN** l’utilisateur passe de Vue reprojetée à Scène 3D puis revient à Vue reprojetée
- **THEN** la carte et les trames reprojetées de l’œil gauche et de l’œil droit sont de nouveau affichées
- **AND** la ligne de visée, l’écart interoculaire et la projection choisie sont conservés.

#### Scenario: Onglets disponibles

- **WHEN** l’application est ouverte
- **THEN** la barre d’onglets présente seulement Vue reprojetée et Scène 3D
- **AND** la navigation au clavier entre les onglets passe de l’un à l’autre.

#### Scenario: Cartouche de scène commun aux onglets

- **WHEN** la scène de calibration est affichée
- **THEN** le cartouche supérieur gauche présente l’icône cube, le nom de fichier `reference-scene.glb` et un chevron
- **AND** le cartouche ouvre le menu de scène, et aucun bouton d’import séparé n’est affiché.

#### Scenario: Redimensionnement de la fenêtre

- **WHEN** la fenêtre est redimensionnée ou passe en plein écran
- **THEN** l’onglet actif et ses commandes restent visibles sans défilement de la page
- **AND** les trames et la carte sont affichées à leur rapport d’aspect.

### Requirement: Exploration de la scène 3D

L’onglet Scène 3D SHALL afficher la scène chargée avec une caméra d’inspection indépendante. L’utilisateur SHALL pouvoir orbiter en glissant, translater avec Maj et glisser, zoomer avec la molette et recentrer la caméra. Deux repères et leurs volumes de visée SHALL indiquer les centres et le champ des caméras d’analyse. Chaque repère SHALL être relié au sol de la scène par un trait vertical.

#### Scenario: Déplacement de la caméra libre

- **WHEN** l’utilisateur orbite, déplace ou zoome la caméra libre
- **THEN** la perspective de la scène change et les réglages de visée et de stéréo sont conservés.

#### Scenario: Nouvelle scène ou recentrage

- **WHEN** l’utilisateur charge une autre scène ou actionne Recentrer
- **THEN** la caméra d’inspection cadre la scène active
- **AND** les repères affichent les centres et la visée configurés dans la Vue reprojetée.

#### Scenario: Barre d’aide de la caméra

- **WHEN** l’onglet Scène 3D est affiché
- **THEN** la barre inférieure présente Recentrer suivi de « Glisser : orbiter », « Maj + glisser : déplacer » et « Molette : zoom »
- **AND** aucun mode d’exploration depuis le centre n’est proposé.

## ADDED Requirements

### Requirement: Menu de scène et récents

Le menu de scène SHALL proposer « Ouvrir un fichier .glb… » puis une section « Récents ». Cette section SHALL lister les GLB intégrés et les fichiers ouverts depuis le chargement de la page, avec leur nom de fichier et leur taille en Mo, et cocher la scène active. Choisir une entrée SHALL charger cette scène. Les fichiers ouverts SHALL rester en mémoire pour la session seulement.

#### Scenario: Ouverture d’un GLB depuis le menu

- **WHEN** l’utilisateur choisit « Ouvrir un fichier .glb… » puis sélectionne un fichier autonome
- **THEN** la scène se charge, le cartouche affiche le nom de ce fichier
- **AND** le fichier apparaît coché en tête des Récents.

#### Scenario: Retour à une scène récente

- **WHEN** l’utilisateur choisit dans les Récents un GLB intégré ou un fichier déjà ouvert pendant la session
- **THEN** cette scène remplace la scène courante sans redemander le fichier
- **AND** la coche passe sur l’entrée choisie.

#### Scenario: Rechargement de la page

- **WHEN** l’utilisateur recharge la page après avoir ouvert des fichiers
- **THEN** les Récents ne présentent plus que les GLB intégrés.

#### Scenario: Navigation au clavier

- **WHEN** le menu est ouvert au clavier
- **THEN** les flèches parcourent les entrées, Entrée choisit l’entrée active et Échap referme le menu en rendant le focus au cartouche.

#### Scenario: Échec du chargement

- **WHEN** le fichier choisi n’est pas un GLB autonome valide
- **THEN** le message d’erreur actuel s’affiche, la scène courante reste active et la coche ne change pas.

## REMOVED Requirements

### Requirement: Exploration depuis le centre

**Reason**: La maquette de la Scène 3D ne garde que la vue globale. L’exploration à 360° depuis l’origine double ce que la Vue reprojetée permet déjà en pilotant la ligne de visée.

**Migration**: Pour regarder autour de l’origine, orienter la ligne de visée dans la Vue reprojetée, au clavier ou en glissant sur la carte ou sur une trame.
