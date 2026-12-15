## 1. Données de l’horizon

- [x] 1.1 Écrire `references/ossau/telecharge_horizon.py` (quatre grilles MNT LiDAR HD + SRTM3 combinées, centrées sur le point de vue) et ignorer `references/ossau/donnees/` ; vérifier que `references/ossau/donnees/horizon.npz` existe, sans valeur hors de −100 m à 5000 m, et que `git status` ne le montre pas
- [x] 1.2 Vérifier que rien n’a été écrit dans `quince/` (`git -C ../quince status` inchangé et pas de nouveau fichier dans `quince/ossau/donnees/`)

## 2. Script Blender

- [x] 2.1 Relief composite (2 m puis grilles de l’horizon), grille polaire sur 360° jusqu’à 8,5 km et marche de visibilité à pas variable ; vérifier dans la sortie du script le nombre de sommets vus et la distance maximale
- [x] 2.2 Dôme sur toute la sphère et coordonnées de texture par coin avec raccord en répétition ; vérifier sur un essai qu’aucun triangle n’a d’écart de longitude de plus d’un demi-tour
- [x] 2.3 Objets de relief de l’horizon dans la scène Cycles (EXR temporaires, courbure, grilles grossières abaissées sous les fines) et panorama 360° × 180° ; vérifier sur un rendu `--essai` qu’il n’y a pas de bande vide sous l’horizon vers l’arrière
- [x] 2.4 Générer `references/ossau-helicoptere.glb` en réglages par défaut ; vérifier qu’il pèse moins de 30 Mo

## 3. Vérification dans Kumquat

- [x] 3.1 Avec Chromium et WebGPU (Playwright), vérifier les trames à 0°, 90°, 180° et −90° de lacet, puis à +90° et −90° de tangage : du relief jusqu’à l’horizon et le ciel au zénith, sans fond de scène ni erreur dans la console
- [x] 3.2 Vérifier que le terrain désert et la calibration s’affichent comme avant, et que `npm run build` passe

## 4. Documentation

- [x] 4.1 Mettre à jour `references/README.md` (sources, commande de téléchargement, régénération) et l’étape 10 de `README.md` ; vérifier `openspec validate --strict extend-ossau-full-sphere`

## Workflow follow-up

- Archiver le changement, fusionner dans `main`, puis recompiler la branche `test/offline-release` si l’utilisateur le demande.
