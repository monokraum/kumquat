# Spec Delta

## MODIFIED Requirements

### Requirement: Aperçu par œil dans la page de comparaison

L’onglet Vue reprojetée SHALL afficher la carte au-dessus des deux trames. La carte de l’œil choisi SHALL prendre la forme d’un panorama équirectangulaire, de six faces dépliées en croix pour la cubemap et l’EAC, d’une carte carrée pour l’octaédrique, ou de deux disques avant et arrière pour la stéréographique. Un contrôle segmenté « Œil gauche / Œil droit » SHALL choisir l’œil affiché. L’œil gauche SHALL être sélectionné par défaut.

#### Scenario: Ouverture de la scène de référence

- **WHEN** la scène de référence est chargée avec les réglages par défaut
- **THEN** les deux trames reprojetées et la cubemap de l’œil gauche sont visibles dans l’onglet Vue reprojetée.

#### Scenario: Sélection de l’œil et de la projection

- **WHEN** l’utilisateur choisit l’œil droit ou change de projection
- **THEN** la carte affiche la projection correspondante issue de la scène active.

### Requirement: Empreinte du champ de vision

La carte SHALL tracer le contour du champ de vision à partir des paramètres de caméra du rendu et suivre le lacet, le tangage et le roulis. Le tracé SHALL suivre les raccords de la projection. Un bouton « Champ caméra », actif par défaut, SHALL afficher ou masquer ce contour.

#### Scenario: Visée sur une jonction de cubemap

- **WHEN** le champ de vision traverse une jonction de la cubemap ou de l’EAC
- **THEN** le contour se poursuit sur les faces touchées et reste à l’intérieur de celles-ci.

#### Scenario: Visée au raccord équirectangulaire

- **WHEN** le champ de vision traverse le raccord du panorama
- **THEN** le contour se répartit sur les deux bords du panorama sans segment artificiel à travers son centre.

#### Scenario: Visée sur un bord de la carte octaédrique

- **WHEN** le champ de vision traverse une coupure dans l’hémisphère arrière représenté sur les bords du carré
- **THEN** le contour se poursuit aux emplacements correspondants du carré sans segment artificiel à travers la carte.

#### Scenario: Visée au raccord stéréographique

- **WHEN** le champ de vision traverse le bord commun des deux hémisphères
- **THEN** le contour se prolonge sur les deux disques sans segment artificiel entre eux.

#### Scenario: Modification du roulis ou du tangage

- **WHEN** l’utilisateur modifie le roulis ou le tangage
- **THEN** le contour suit l’orientation et le champ de la vue reprojetée.

#### Scenario: Masquage du contour

- **WHEN** l’utilisateur désactive le bouton Champ caméra
- **THEN** le contour disparaît de la carte, le bouton annonce son état inactif
- **AND** le glissement sur la carte et les deux trames continuent de suivre la visée.

## ADDED Requirements

### Requirement: Carte de densité angulaire

La Carte de projection SHALL proposer un bouton « Densité de pixels » qui affiche les pixels par stéradian de la projection sélectionnée, avec une légende en px/sr. Les cinq projections SHALL utiliser la même échelle et leur disposition habituelle. Le contour du champ de vision, s’il est affiché, le glissement et les deux rendus reprojetés SHALL rester utilisables dans ce mode.

#### Scenario: Activation et retour à l’aperçu

- **WHEN** l’utilisateur active le bouton Densité de pixels dans la Carte de projection
- **THEN** la carte affiche la densité avec une légende en px/sr et le bouton annonce son état actif
- **AND** une seconde activation réaffiche l’image de l’œil sélectionné.

#### Scenario: Comparaison de deux répartitions

- **WHEN** l’utilisateur passe de la cubemap au panorama équirectangulaire en mode densité
- **THEN** l’échelle reste identique et la carte suit la projection sélectionnée
- **AND** la cubemap montre une densité plus forte dans les coins des faces et le panorama une densité plus forte près des pôles.

#### Scenario: Visée sur les disques stéréographiques

- **WHEN** l’utilisateur active la densité stéréographique et déplace la visée à travers le raccord
- **THEN** la densité reste fixe, les zones hors disque restent vides et le contour passe entre les deux disques
- **AND** les deux trames suivent la nouvelle orientation.

## REMOVED Requirements

### Requirement: Repères de comparaison des angles

**Reason**: La maquette de la Carte de projection ne garde que le choix de l’œil, le Champ caméra et la Densité de pixels. La densité angulaire compare la répartition des pixels entre les projections de façon plus directe que les cercles de 6°.

**Migration**: Activer Densité de pixels pour comparer les projections. Les cercles restent disponibles dans l’historique Git s’il faut les restaurer.
