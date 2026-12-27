---
title: "Contrat d'interface – <Nom>"
subtitle: "<Sous-titre>"
version: "1.0"
date: "<YYYY-MM-DD>"
format: "JSON"
auth: "<ex: Bearer token / API Key / None>"
classification: "Document technique – Confidentiel"
doc_type: "contrat d'interface"
---

## Conventions générales

- **Protocole** : HTTPS
- **Format** : JSON (UTF-8)
- **Authentification** : <décrire>
- **Base URL** : `<https://...>`
- **En-têtes communs** :

| En-tête | Obligatoire | Description |
|---|---|---|
| `Content-Type` | Oui | `application/json` |
| `Authorization` | Oui | `Bearer <token>` |

## <Nom de l'endpoint>

Description courte de ce que fait l'endpoint.

- **Méthode** : `POST`
- **URL** : `/api/v1/resource`
- **Authentification** : requise

### Paramètres / corps de requête

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `id` | string | Oui | Identifiant |
| `name` | string | Non | Nom |

### Exemple de requête

```json
{
  "id": "123",
  "name": "exemple"
}
```

### Réponse succès (200)

| Champ | Type | Description |
|---|---|---|
| `status` | string | `ok` |

### Exemple de réponse

```json
{
  "status": "ok"
}
```

### Erreurs

| Code | Signification | Quand |
|---|---|---|
| 400 | Requête invalide | Champ manquant/mal formé |
| 401 | Non authentifié | Token absent/invalide |
| 500 | Erreur serveur | Erreur inattendue |

## Annexe : notes

- <notes, limites, TODO>
