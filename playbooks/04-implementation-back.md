# 04 — Implémentation back (Java / Python / autre)

**Objectif** : implémenter une API conforme au contrat, robuste et lisible.

## Actions
1. Relire le contrat : endpoints, schémas, erreurs, règles métier. Le contrat prime.
2. Modéliser le domaine simplement (noms métier clairs) ; séparer transport (controller) / métier (service/use case) / accès données (repo).
3. Implémenter endpoint par endpoint :
   - validation des entrées (ne jamais faire confiance au client) ;
   - erreurs structurées cohérentes avec le contrat (codes, messages utiles, pas de fuite interne) ;
   - idempotence/transactions là où c'est nécessaire.
4. Robustesse : timeouts sur appels externes, retries avec prudence, logs utiles (sans données sensibles), config hors code.
5. Sécurité de base : auth/authz selon contrat, contrôle d'accès, pas de secret en dur.
6. Tests : unitaires sur la logique métier + tests d'intégration/API (contrat, cas erreur, limites).

## Conventions par stack (à adapter au projet)
- **Java (Spring)** : Controller → Service → Repository, DTO distincts des entités, validation (Bean Validation), gestion d'erreurs centralisée (@ControllerAdvice), tests JUnit/Mockito + @SpringBootTest/MockMvc.
- **Python (FastAPI/Django/Flask)** : routers/views minces, services métier, schémas Pydantic/serializers, gestion d'exceptions cohérente, tests pytest + client de test (TestClient/APIClient).

## Sortie (gate)
- [ ] Conforme au contrat (succès + erreurs) et aux règles métier.
- [ ] Tests back passent, migration/config documentée.

## Skills
- `clean-code`, `clean-architecture`, `domain-driven-design`, `system-design`, `release-it`, `working-with-legacy-code`.
