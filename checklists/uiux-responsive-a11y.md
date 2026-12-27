# Checklist UI/UX — Responsive & Accessibilité

## Responsive
- [ ] Mobile-first : utilisable sur petit écran (320-390px) sans scroll horizontal.
- [ ] Breakpoints vérifiés (mobile / tablette / desktop).
- [ ] Texte lisible sans zoom ; pas de contenu tronqué/chevauché.
- [ ] Images/médias contraints (max-width), pas de débordement.
- [ ] Actions principales visibles sans défilement excessif.

## Hiérarchie & contenu
- [ ] Une action principale claire par écran.
- [ ] Hiérarchie visuelle nette (titre > sous-titre > contenu > action).
- [ ] Libellés clairs, pas de jargon inutile ; erreurs compréhensibles et actionnables.

## États
- [ ] Chargement (skeleton/spinner) présent.
- [ ] État vide utile (quoi faire ensuite).
- [ ] Erreur affichée près de la source + moyen de réessayer.
- [ ] Succès/confirmation pour les actions critiques.

## Accessibilité (base)
- [ ] Contraste texte/fond suffisant (≥ 4.5:1 texte normal).
- [ ] Cibles tactiles ≈ 44x44px min.
- [ ] Focus clavier visible ; navigation clavier possible.
- [ ] Labels sur les champs (pas placeholder seul) ; messages d'erreur liés.
- [ ] Images informatives avec alt ; icônes décoratives ignorées.
- [ ] Pas d'info portée uniquement par la couleur.

## Microinteractions
- [ ] Feedback immédiat au clic/submit (désactivation/chargement).
- [ ] Transitions sobres (respecter prefers-reduced-motion si possible).
