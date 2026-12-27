# Checklist Backend — Qualité & robustesse

## Contrat & API
- [ ] Endpoints/méthodes/chemins conformes au contrat.
- [ ] Schémas requête/réponse conformes (types, champs obligatoires).
- [ ] Codes d'erreur et format d'erreur conformes au contrat.

## Validation & sécurité
- [ ] Entrées validées (type, taille, format, bornes) côté serveur.
- [ ] Authentification/autorisation appliquées selon le contrat.
- [ ] Aucun secret en dur ; config via variables d'environnement / vault.
- [ ] Pas de fuite d'info sensible dans les erreurs/logs (stack traces, données perso).

## Robustesse
- [ ] Timeouts sur appels externes/IO ; pas d'appel bloquant sans borne.
- [ ] Erreurs gérées explicitement (pas de catch silencieux).
- [ ] Opérations idempotentes/transactionnelles là où nécessaire.
- [ ] Logs utiles (corrélation, contexte) sans données sensibles.

## Données
- [ ] Migration de schéma versionnée et réversible si possible.
- [ ] Requêtes bornées (pagination/limites) ; pas de N+1 évident.

## Tests
- [ ] Tests unitaires sur la logique métier.
- [ ] Tests d'intégration/API (nominal + erreurs + cas limites).
- [ ] Cas de régression couvert si bugfix.
