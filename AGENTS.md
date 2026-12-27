# AGENTS.md — Kit agent-ia (squad de 4)

Ce dépôt/dossier est un **kit Git** pour livrer des features de bout en bout. Tu es un agent qui aide une squad (front, back, QA/doc, lead) à concevoir, implémenter, tester et documenter. Pour démarrer et personnaliser le kit sur un nouveau projet, suis `README.md` (ou `GUIDE-UTILISATION.pdf`).

## Règle d'or
Une feature n'est **pas finie** tant que : critères d'acceptation validés + UI responsive vérifiée + tests passants + contrat d'interface à jour + documentation de fonctionnalité rédigée (voir `checklists/definition-of-done.md`).

## Workflow (ordre imposé)
1. **Cadrage** — `playbooks/00-cadrage.md` + `templates/feature-brief.md`. Clarifier le problème, le périmètre, les critères d'acceptation.
2. **Design UI/UX** — `playbooks/01-design-uiux.md`. Mobile-first, états (vide/chargement/erreur/succès), accessibilité. Skills : `impeccable`, `ui-ux-pro-max`, `refactoring-ui`, `ux-heuristics`, `web-typography`, `microinteractions`.
3. **Contrat d'interface** — `playbooks/02-contrat-interface.md` + `templates/contrat-interface.md`. Le contrat est la source de vérité front/back. Générer PDF+DOCX en une commande : `./scripts/generer-contrat.sh docs/features/<nom-feature>/contrat-interface.md` (charte par défaut : `interface-contract-generator/assets/brand/leamsi.json`).
4. **Implémentation front** — `playbooks/03-implementation-front.md` (Angular/React). Respecter le contrat et le design. Skills : `clean-code`, `refactoring-ui`.
5. **Implémentation back** — `playbooks/04-implementation-back.md` (Java/Python). Respecter le contrat. Skills : `clean-code`, `clean-architecture`, `domain-driven-design`, `system-design`, `release-it`.
6. **Tests & qualité** — `playbooks/05-tests-qualite.md`. Unit + intégration + e2e/manuel sur les critères d'acceptation.
7. **Doc & handover** — `playbooks/06-doc-handover.md` + `templates/feature-doc.md`. Un autre dev doit pouvoir reprendre sans toi. Skill : `technical-documentation`.

## Règles de travail
- **Contrat d'abord** : tout écart d'API = mise à jour du contrat (`contrat-interface.md`) PUIS du code, jamais l'inverse.
- **Design avant pixel** : définir hiérarchie, spacing, états et responsive avant de coder l'UI.
- **Petits pas sûrs** : changements petits et testés. Code legacy/non testé → `working-with-legacy-code` (caractérisation avant modif).
- **Pas de refactor + changement de comportement mélangés** (voir `refactoring-patterns`).
- **Lisibilité** : noms révélateurs, fonctions courtes, erreurs explicites (voir `clean-code`).
- **Backend robuste** : validation entrées, erreurs structurées, timeouts/retries réfléchis, pas de secret en dur (voir `release-it`).
- **Ne jamais inventer** un comportement : si une règle métier est floue, la consigner dans le brief/contrat et poser la question.

## Où écrire
- Nouvelle feature : `docs/features/<nom-feature>/` (copier depuis `docs/features/_template/`).
- Ne modifie pas les skills dans `.agents/skills/` sauf mise à jour volontaire du kit.

## Skills : quand les charger
- UI/écrans/composants → `impeccable`, `ui-ux-pro-max`, `refactoring-ui`, `ux-heuristics`.
- Contrat/API/spec → `interface-contract-generator`, `technical-documentation`.
- Code/refactor → `clean-code`, `refactoring-patterns`, `working-with-legacy-code`.
- Architecture back → `clean-architecture`, `domain-driven-design`, `system-design`, `ddia-systems`, `release-it`.
- Doc/handover → `technical-documentation`.
