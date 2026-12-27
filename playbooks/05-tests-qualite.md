# 05 — Tests & qualité

**Objectif** : prouver que la feature marche (cas nominal + erreurs) et ne casse pas l'existant.

## Actions
1. Dresser le plan de test depuis les critères d'acceptation (`templates/test-plan.md`).
2. **Back** : tests unitaires (logique) + intégration/API (status codes, schémas, erreurs, limites). Couvrir les cas refusés.
3. **Front** : tests unitaires/composants (rendu des états, validation) + e2e sur le parcours critique.
4. **Contrat** : vérifier que les requêtes/réponses réelles correspondent au contrat (exemples à jour).
5. **Non-régression** : lancer la suite existante du projet.
6. **UI/UX manuelle** : parcourir la checklist `checklists/uiux-responsive-a11y.md` sur mobile + desktop.
7. **Back qualité** : parcourir `checklists/backend-quality.md`.
8. Corriger ; ne pas désactiver un test pour le faire passer (comprendre la cause).

## Minimum attendu
- [ ] Cas nominal + principaux cas d'erreur couverts.
- [ ] Tests automatisés au vert (CI/local).
- [ ] Parcours critique vérifié manuellement (responsive).
- [ ] Aucune régression connue.

## Skills
- `working-with-legacy-code` (mettre du code non testé sous test), `clean-code` (tests lisibles).
