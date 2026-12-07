# Tasks

## 1. Survol

- [x] 1.1 Ajouter les variables de mouvement et les transitions de survol dans `src/style.css`, avec la règle `prefers-reduced-motion`. Vérifier avec Playwright que la couleur du bouton Champ caméra prend une valeur intermédiaire pendant le survol, et que le bouton Densité de pixels désactivé ne change pas.

## 2. Indicateurs de sélection

- [x] 2.1 Créer `src/selection-indicator.ts` et ajouter les indicateurs dans `index.html` et `src/style.css` pour les onglets et le choix de l’œil. Les brancher dans `src/main.ts`. Vérifier avec `npm run build`.
- [x] 2.2 Vérifier avec Playwright :
  - à mi-transition, l’indicateur est entre les deux options, à la souris comme au clavier ;
  - à la fin, il couvre exactement l’option sélectionnée ;
  - au retour dans la Vue reprojetée et après un redimensionnement, il est placé sans glissement ;
  - avec `reducedMotion: 'reduce'`, il saute directement ;
  - aucune page ne défile et la console ne montre aucune erreur.

## Workflow follow-up

- Archiver le changement après revue, puis fusionner dans `main` si l’utilisateur le demande.
