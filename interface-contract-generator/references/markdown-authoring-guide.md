# Conventions du markdown source

Ce guide décrit comment structurer le `.md` source d'un contrat d'interface
pour qu'il se transforme correctement en PDF (via `build_html.py` +
`render_pdf.py`) et en `.docx` (via `build_docx.js`). Les deux scripts
attendent exactement les mêmes conventions — les respecter évite les bugs
qu'on a rencontrés en développant ce skill.

## Frontmatter (optionnel mais recommandé)

En tête de fichier, entre deux lignes `---` :

```
---
title: APIs VSAT Survey
subtitle: Spécification d'interface pour l'intégration des APIs Survey VSAT
doc_type: Document technique — Contrat d'interface
version: "1.0"
date: 17 août 2026
format: JSON / XML / REST
auth: Bearer JWT
classification: Interne
---
```

Uniquement des paires `clé: valeur` à plat — pas de listes, pas
d'imbrication. Ces valeurs remplissent la page de couverture et l'en-tête
de chaque page. Si absent, des valeurs par défaut génériques sont utilisées
(voir les scripts).

## Numérotation des sections — NE JAMAIS numéroter à la main

**Erreur rencontrée deux fois pendant le développement de ce skill** : la
numérotation manuelle des titres (`## 3. searchClt`, `## 4. getDataUsage`,
...) désynchronise systématiquement d'une table des matières entretenue à
la main (`1. [searchClt](#3-searchclt)` etc.) dès qu'une section est
ajoutée, retirée, ou réordonnée. Les deux corrections effectuées sur ce
document en témoignent.

**La règle du skill : écrire les titres `##` SANS numéro.**

```
## searchClt
## getDataUsage
```

Les scripts numérotent automatiquement dans l'ordre du document, et
génèrent la table des matières à partir de cette même numérotation — donc
titre et TOC ne peuvent plus diverger.

**Exception : les sections "Annexe"** ne sont jamais numérotées. Un titre
`## Annexe : Gestion des erreurs` reste tel quel.

Ne pas écrire de section `## Table des matières` à la main — si elle
existe dans le fichier source, les scripts l'ignorent silencieusement et
génèrent la leur. Autant la supprimer pour éviter la confusion.

## Sous-titres

- `### Sous-section` → bandeau plein (fond primaire, texte blanc). Utiliser
  pour les sous-parties d'une API (Requête, Réponse, Champs...).
- `#### Détail` → titre simple coloré, sans fond. Pour un niveau encore
  plus fin (ex. "Champs obligatoires" sous "Requête").

## Listes — toujours une ligne vide avant

**Deuxième bug rencontré en production** : une liste `- item` collée
directement après un paragraphe (sans ligne vide entre les deux) est
absorbée dans le paragraphe comme texte brut au lieu de devenir une vraie
liste à puces.

```
❌ Incorrect :
Les endpoints suivants retournent une erreur :
- getTerminalInfos
- getOperations

✅ Correct :
Les endpoints suivants retournent une erreur :

- getTerminalInfos
- getOperations
```

Vérifier systématiquement ce point avant de livrer — c'est l'erreur de
formatage la plus fréquente et la plus facile à manquer à la relecture.

## Tableaux

Syntaxe GFM standard, ligne de séparation obligatoire :

```
| Champ | Type | Description |
|-------|------|--------------|
| `foo` | string | ... |
```

Rendu avec en-tête sur fond primaire, lignes zébrées.

## Blocs de code

Toujours avec balise de langage (même si non utilisée pour la coloration
exacte, elle documente l'intention) :

````
```json
{ "hasError": false }
```
````

Fond `colors.primaryDark` (rouge profond `#7F1010` dans la charte Leamsi, violet foncé dans la charte Synelia), coloration légère (chaînes, balises XML, nombres).

## Callouts (citations `>`)

```
> **Note :** texte informatif standard.

> **⚠ Attention :** ou **Exception :** ou **À confirmer :** → bascule
> automatiquement en style orange (avertissement) au lieu du style bleu
> (information) par défaut.
```

La détection se fait sur le premier mot en gras de la citation. Mots-clés
qui déclenchent le style avertissement : `Exception`, `À confirmer`,
`Attention`, `Warning`. Tout le reste (`Note`, etc.) reste en style info.

## Copyright / contenu réutilisé

Si le contrat documente un format hérité d'un système tiers (payloads
d'API existants, schémas de partenaires), ce sont des faits techniques
(noms de champs, structures), pas du contenu à citer — les reproduire
intégralement dans les exemples de requête/réponse est normal pour ce
type de document, contrairement à de la prose éditoriale.
