# 00 — Cadrage

**Objectif** : comprendre le problème et définir ce qui sera livré (avant de designer/coder).

## Entrées
- Demande métier / ticket / besoin utilisateur.

## Actions
1. Dupliquer `docs/features/_template/` → `docs/features/<nom-feature>/`.
2. Remplir `feature-brief.md` :
   - problème utilisateur (le “pourquoi”), pas la solution ;
   - acteurs / rôles ;
   - parcours nominal + cas limites ;
   - critères d'acceptation testables (Given/When/Then ou liste vérifiable) ;
   - hors-scope explicite ;
   - contraintes (perfs, sécu, données, délais).
3. Lister les questions ouvertes et les valider (ne pas deviner une règle métier).

## Sortie (gate)
- [ ] Brief validé, critères d'acceptation clairs, hors-scope noté.

## Skills utiles
- `inspired-product` (cadrer la valeur), `design-everyday-things` (modèle mental utilisateur).
