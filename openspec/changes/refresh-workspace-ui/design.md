# Design

## Context

Le changement suit les maquettes locales `.assets/A · Vue reprojetée@2x(1).png`, `.assets/A · Scène 3D@2x(1).png`, `.assets/image.png` (menu de scène) et `.assets/image copy.png` (commandes de la carte).

État actuel concerné :

- **Cartouche de scène** : un `<select id="reference">` superposé au libellé, plus un `<label>` « Ouvrir un GLB » relié à `<input type="file">`. `src/scenes.ts` découvre les GLB de `references/` avec `import.meta.glob` et leur donne un libellé lisible.
- **Mesure GPU** : la case `#reprojection-timing` active `updateReprojectionTiming`. La mesure rejoue le composite sur une cible hors écran avec `trackTimestamp` et ne garde que la dernière valeur.
- **Carte** :
  - `src/projection-view.ts` dessine l’image lue sur le GPU, puis les contours sur un second canvas.
  - Les cercles de 6° viennent de `projectionAngleCircles` dans `src/projection-footprint.ts`.
  - La densité existe sur `codex/projection-saturation-map` (commit `6d3ab6b`), dans `src/projection-density.ts` et les modifications de `projection-view.ts`, `main.ts`, `index.html` et `style.css`. Cette branche est partie de `main` avant le retrait du Rendu direct et du Studio éclairé.
- **Scène 3D** : `src/scene-explorer.ts` gère l’orbite et un mode de marche fourni par `src/scene-walk-controls.ts`. Le rig des caméras dessine une sphère par œil et un volume de visée filaire semi-transparent.

## Goals / Non-Goals

**Goals:**

- Reproduire la structure, les libellés et la hiérarchie visuelle des maquettes, en gardant le thème sombre existant.
- Reprendre le calcul de densité tel quel, déjà vérifié sur la branche codex, et n’adapter que son intégration.

**Non-Goals:**

- Ne pas conserver les imports entre les rechargements (pas d’IndexedDB).
- Ne pas modifier le pipeline de reprojection ni la méthode de mesure GPU.
- Ne pas ajouter de police web : le livrable reste hors ligne et utilise les polices système déjà déclarées.

## Decisions

### Menu de scène

- **Motif « menu button » ARIA plutôt qu’un `<select>` natif.**
  - Le bouton du cartouche porte `aria-haspopup="menu"` et `aria-expanded`.
  - Le menu contient un `menuitem` « Ouvrir un fichier .glb… », un séparateur, le titre « Récents » et des `menuitemradio`, avec `aria-checked` sur la scène active.
  - Le focus se déplace entre les entrées avec les flèches, Début et Fin. Échap et un clic extérieur referment le menu.
  - Un `<select>` ne permettrait ni l’entrée d’ouverture, ni la taille alignée à droite, ni la coche.
- **Registre des récents dans `src/scenes.ts`.**
  - Chaque entrée garde `{ id, fileName, size?, source }`, où `source` est l’URL d’une référence intégrée ou l’objet `File` importé.
  - Un import par le menu ou par glisser-déposer ajoute ou remonte l’entrée en tête. Les références jamais ouvertes restent ensuite dans l’ordre de `references/`.
  - Les `File` sont gardés en mémoire : rechoisir une entrée relit `file.arrayBuffer()` sans redemander le fichier.
  - Un échec de chargement ne modifie ni l’ordre ni la coche.
- **Taille des références intégrées.**
  - Dans le livrable, les GLB sont des URL `data:` et leur taille n’est pas connue sans lecture.
  - À la première ouverture du menu, l’application lit chaque référence et garde ses octets. Le chargement de la scène réutilise ces octets.
  - La taille est affichée en Mo (10⁶ octets) avec une décimale, au format `fr`. Elle vaut « — » tant que la lecture n’est pas finie.
- **Nom affiché.** Le cartouche et les récents montrent le nom de fichier (`reference-scene.glb`, `canyon-stylise.glb`). La table des libellés lisibles de `scenes.ts` est supprimée.

### Temps de calcul GPU

- **Mesure toujours active.** La case est retirée, mais `updateReprojectionTiming` garde le même déclenchement : après chaque rendu dont l’orientation change, une seule mesure à la fois, avec une file d’au plus une mesure.
- **Statistiques par contexte.**
  - Un tampon circulaire garde les 30 dernières durées du contexte `projection:revision`. Il est vidé quand ce contexte change, quand l’utilisateur quitte la Vue reprojetée et quand une nouvelle scène est chargée.
  - La moyenne et le maximum portent sur ce tampon.
- **Budget d’image.**
  - Au démarrage, l’application estime la fréquence de l’écran à partir de la médiane de 30 intervalles `requestAnimationFrame`. Elle l’arrondit à la fréquence courante la plus proche : 60, 75, 90, 120, 144, 165 ou 240 Hz.
  - Le budget vaut `1000 / Hz` ms. La jauge affiche `min(1, durée / budget)`.
  - Si la page est masquée pendant l’estimation, la fréquence par défaut est 60 Hz.
- **Sans `timestamp-query`.** Le panneau affiche « Indisponible » et masque l’indicateur « En direct », la jauge et les statistiques.

### Carte de projection

- **Reprise de la densité.**
  - Appliquer le commit `6d3ab6b` sans son dossier OpenSpec et résoudre les conflits avec `main`.
  - Le libellé devient « Densité de pixels », avec une icône de grille, et la légende px/sr reste sous la carte.
  - Le choix de l’œil reste désactivé en mode densité, comme sur la branche codex, puisque la densité ne dépend pas de l’œil.
- **Champ caméra.** Un bouton `aria-pressed`, actif par défaut. `drawOutline` ne trace pas l’empreinte quand il est inactif. Le glissement sur la carte reste actif dans les deux cas.
- **Choix de l’œil.** Les deux boutons radio du fieldset actuel restent en place et sont stylés en contrôle segmenté. La sémantique radio et la navigation au clavier sont donc gardées.
- **Retrait des Repères d’angle.** Supprimer `projectionAngleCircles`, ses constantes, l’option `showAngleCircles` et la case à cocher.

### Scène 3D

- **Retrait du mode de marche.**
  - Supprimer `src/scene-walk-controls.ts`, `setWalking`, le rappel `onWalkModeChange`, le bouton « Depuis le centre » et l’aide associée.
  - `reset()` ne fait plus que recadrer l’orbite.
- **Rig.**
  - Ajouter pour chaque œil un segment vertical, de la couleur de l’œil, entre le repère et le plan de la grille.
  - Rendre les faces du volume un peu plus opaques (0,075 → 0,14) pour obtenir le remplissage de la maquette.
  - La géométrie du volume ne change pas.
- **Fond et grille.** Fond neutre `#111214` au lieu du bleu nuit `#0c121e`. La grille passe à des gris neutres, avec des axes centraux plus clairs, pour que les panneaux colorés ressortent comme dans la maquette.

### Finitions

- **Centrer.** Reçoit une icône de viseur en SVG inline, sans dépendance.
- **Badge WebGPU.** Affiche « WebGPU » en mono, puis l’état en gris (« actif », « logiciel », « indisponible »). La pastille est bleue quand WebGPU est prêt. Les états d’erreur gardent leur couleur actuelle.
- **Texte d’aide.** Devient « Glisser dans les vues pour orienter la ligne de visée. ».

## Risks / Trade-offs

- [La lecture des références à l’ouverture du menu coûte environ 2 Mo de mémoire et un court délai] → La lecture n’a lieu qu’une fois, et ses octets servent ensuite au chargement de la scène.
- [La mesure permanente ajoute une passe hors écran après chaque changement d’orientation] → La passe ne prend qu’environ 0,6 ms sur la RTX 3050 de test. Une seule mesure est en vol à la fois, et la boucle de rendu n’est pas bloquée.
- [La reprise de `6d3ab6b` provoque des conflits avec `main`] → Seuls `main.ts`, `index.html` et `style.css` divergent nettement. Le calcul dans `projection-density.ts` reprend sans conflit, et la tâche de reprise vérifie la densité aux centres et aux bords.
- [La suppression des cercles et du mode de marche retire des fonctions documentées] → Les exigences REMOVED donnent la migration, et le README est mis à jour dans la même tâche que le code.
