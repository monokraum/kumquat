# fullscreen-scene-workspace Specification

## Purpose
Consulter les rendus stéréo et explorer la scène analysée dans un espace de travail qui tient dans la fenêtre.

## Requirements

### Requirement: Vues par onglets dans la fenêtre

L’application SHALL occuper la fenêtre sans défilement, proposer les onglets Vue reprojetée et Scène 3D et ouvrir la Vue reprojetée par défaut. Elle SHALL ne proposer aucun onglet de rendu direct. La sélection de la scène et le diagnostic WebGPU SHALL être accessibles depuis chaque onglet. Le contrôle plein écran SHALL utiliser le mode du navigateur lorsqu’il est disponible.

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
- **THEN** le cartouche supérieur gauche présente l’icône cube et le libellé Scène de référence
- **AND** ce libellé ouvre le sélecteur et l’action Ouvrir un GLB ouvre le sélecteur de fichiers.

#### Scenario: Redimensionnement de la fenêtre

- **WHEN** la fenêtre est redimensionnée ou passe en plein écran
- **THEN** l’onglet actif et ses commandes restent visibles sans défilement de la page
- **AND** les trames et la carte sont affichées à leur rapport d’aspect.

### Requirement: Exploration de la scène 3D

L’onglet Scène 3D SHALL afficher la scène chargée avec une caméra d’inspection indépendante. En vue globale, l’utilisateur SHALL pouvoir orbiter en glissant, translater avec Maj et glisser, zoomer avec la molette et recentrer la caméra. Dans cette vue, deux repères et leurs volumes de visée SHALL indiquer les centres et le champ des caméras d’analyse.

#### Scenario: Déplacement de la caméra libre

- **WHEN** l’utilisateur orbite, déplace ou zoome la caméra libre
- **THEN** la perspective de la scène change et les réglages de visée et de stéréo sont conservés.

#### Scenario: Nouvelle scène ou recentrage

- **WHEN** l’utilisateur charge une autre scène ou actionne Recentrer en vue globale
- **THEN** la caméra d’inspection cadre la scène active
- **AND** les repères affichent les centres et la visée configurés dans la Vue reprojetée.

### Requirement: Exploration depuis le centre

L’onglet Scène 3D SHALL proposer une caméra à l’origine de la scène, orientée vers l’avant à l’entrée dans ce mode. L’utilisateur SHALL pouvoir tourner sur 360° par glissement, se déplacer au clavier et revenir à la vue globale.

#### Scenario: Rotation à 360° depuis le centre

- **WHEN** l’utilisateur passe en exploration depuis le centre et glisse horizontalement
- **THEN** la caméra pivote autour de sa propre position et la visée stéréo reste inchangée.

#### Scenario: Translation puis retour à la vue globale

- **WHEN** l’utilisateur se déplace au clavier puis revient à la vue globale
- **THEN** l’exploration montre les changements de perspective et la vue globale présente de nouveau les repères des caméras d’analyse.
