# 01 — Design UI/UX (responsive, propre)

**Objectif** : concevoir des écrans clairs, responsives et accessibles, avant d'implémenter.

## Actions
1. Partir du `feature-brief.md` (parcours + critères d'acceptation).
2. Définir la structure de chaque écran (mobile-first) :
   - hiérarchie visuelle (titre, action principale, secondaire) ;
   - layout responsive (mobile → tablette → desktop), pas de scroll horizontal ;
   - états obligatoires : chargement, vide, erreur, succès, désactivé, permission refusée.
3. Appliquer les fondamentaux :
   - contraste suffisant, cibles tactiles ≥ 44px, focus visible, labels (pas placeholder seul) ;
   - texte lisible (base 16px, line-height ~1.5), hiérarchie typographique cohérente ;
   - feedback immédiat sur les actions (loading, confirmation, erreur près du champ).
4. Définir les tokens de base si le projet n'en a pas (couleurs sémantiques, spacing, typo) plutôt que des valeurs magiques.
5. Valider contre la checklist `checklists/uiux-responsive-a11y.md`.

## Sortie (gate)
- [ ] Chaque écran décrit avec ses états + comportement responsive.
- [ ] Action principale évidente ; textes/erreurs compréhensibles.
- [ ] Checklist UI/UX-accessibilité passée.

## Skills à charger
- `impeccable` (direction design, critique/polish), `ui-ux-pro-max` (règles UI/UX par stack, palettes/typo).
- `refactoring-ui` (hiérarchie/spacing/couleur), `ux-heuristics` (audit heuristiques).
- `web-typography` (typo), `microinteractions` (feedback/états).
