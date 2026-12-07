# Spec Delta

## MODIFIED Requirements

### Requirement: Mesure GPU du recadrage et du warping

La Vue reprojetée SHALL mesurer en permanence la passe GPU de recadrage et de warping des deux trames de 1920 × 1080, sans commande d’activation. La mesure SHALL porter sur la projection et la ligne de visée courantes et exclure la construction des projections et le rendu de l’interface. Le panneau « Temps de calcul GPU » SHALL afficher la dernière durée, le budget d’une image à la fréquence de l’écran avec une jauge, ainsi que la moyenne et le maximum des dernières mesures du contexte courant.

#### Scenario: Suivi de la ligne de visée

- **WHEN** l’utilisateur change le lacet, le tangage ou le roulis
- **THEN** le temps GPU de la paire est mesuré à la résolution native
- **AND** après un glissement continu la dernière orientation rendue obtient une mesure.

#### Scenario: Changement de contexte de mesure

- **WHEN** l’utilisateur change de projection ou quitte la Vue reprojetée pendant une mesure
- **THEN** un résultat en attente ne remplace pas celui du nouveau contexte
- **AND** la moyenne et le maximum repartent des mesures du nouveau contexte, et la Vue reprojetée mesure la projection active dès le retour.

#### Scenario: Budget et jauge

- **WHEN** une mesure est disponible sur un écran à 60 Hz
- **THEN** le panneau affiche la durée en ms suivie de « / 16,7 ms · 60 Hz »
- **AND** la jauge occupe la part du budget correspondant à la dernière durée, plafonnée à la largeur totale.

#### Scenario: Horodatage GPU absent

- **WHEN** le navigateur permet le rendu WebGPU sans exposer les horodatages GPU
- **THEN** l’interface indique que la mesure GPU est indisponible, sans indicateur « En direct » ni jauge, et le rendu reste utilisable.
