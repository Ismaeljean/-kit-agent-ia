# 02 — Contrat d'interface (source de vérité front/back)

**Objectif** : décrire précisément les endpoints/échanges pour que front et back travaillent en parallèle sans ambiguïté.

## Actions
1. Copier `templates/contrat-interface.md` dans `docs/features/<nom-feature>/contrat-interface.md` et le remplir.
2. Respecter les conventions du générateur (IMPORTANT, évite des bugs de rendu) :
   - titres de sections en `##` **sans numérotation manuelle** (le rendu numérote) ;
   - une **ligne vide** avant chaque liste ;
   - blocs de code pour les payloads JSON/XML.
3. Pour chaque endpoint : méthode, URL, auth, paramètres, body (table champs type/obligatoire/description), réponse succès + exemple, erreurs (codes + sens), notes.
4. Générer les livrables PDF + DOCX (commande dans `README.md` / skill `interface-contract-generator`).
5. Vérifier visuellement le rendu (couverture, table des matières, listes, tableaux) avant de partager.
6. Versionner le `.md` (source) + le PDF/DOCX dans le dossier de la feature.

## Règle
- Le contrat est la **référence**. Un écart détecté côté front ou back => on met à jour le contrat d'abord, puis le code.
- Une variante (ex. sans un endpoint) = copie du `.md` + regénération (ne pas casser l'original).

## Sortie (gate)
- [ ] Contrat `.md` complet, PDF+DOCX générés et relus.
- [ ] Front et back l'ont lu et validé.

## Skill
- `interface-contract-generator` (génération + conventions), `technical-documentation` (clarté).
