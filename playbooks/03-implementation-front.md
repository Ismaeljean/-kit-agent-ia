# 03 — Implémentation front (Angular / React / autre)

**Objectif** : implémenter l'UI conforme au design et au contrat, responsive et maintenable.

## Actions
1. Relire : brief + design + contrat. Identifier les données/états nécessaires.
2. Structurer : composants petits, responsabilités claires ; état explicite (loading/empty/error/data).
3. Intégration API : s'aligner strictement sur le contrat (noms, types, erreurs). Centraliser les appels (service/client) ; typer les DTO.
4. UI responsive : mobile-first, breakpoints cohérents, pas de valeurs magiques (tokens/variables). Gérer clavier/focus.
5. Gérer tous les états de l'écran (pas seulement le happy path) : chargement, vide, erreur actionnable, succès.
6. Accessibilité de base : labels, rôles/ARIA quand nécessaire, navigation clavier, messages d'erreur liés aux champs.
7. Tests : unitaires sur logique/composants clés + test e2e/parcours critique selon le stack du projet.

## Conventions par stack (à adapter au projet)
- **Angular** : composants standalone/modules selon le projet, services pour l'API, Reactive Forms + validators, typage strict, tests (Jasmine/Karma ou Jest) + e2e (Cypress/Playwright).
- **React** : composants fonctionnels, hooks, état serveur (React Query/SWR) si présent, formulaires contrôlés/React Hook Form, tests (Vitest/Jest + Testing Library) + e2e (Playwright/Cypress).

## Sortie (gate)
- [ ] Conforme au contrat et au design (états + responsive).
- [ ] Tests front passent, lint/format OK.

## Skills
- `clean-code`, `refactoring-ui`, `ui-ux-pro-max`, `ux-heuristics`.
