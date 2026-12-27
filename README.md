# Agent-IA Kit (copiable dans vos projets)

Ce dossier est un **kit portable** à copier-coller à la racine d'un projet pour travailler de bout en bout en squad (4 personnes) : cadrage → design UI/UX responsive → contrat d'interface → implémentation (Angular/React + Java/Python) → tests → documentation de fonctionnalité (handover).

## Contenu

- `AGENTS.md` — règles d'orchestration pour les agents (point d'entrée).
- `.agents/skills/` — skills vendored (format `SKILL.md`, portables). Miroirs : `.claude/skills`, `.cursor/skills`, `.codex/skills`.
- `playbooks/` — workflow bout-en-bout (00 → 06).
- `templates/` — modèles à dupliquer par feature (brief, contrat, plan de test, doc, ADR, checklist PR).
- `checklists/` — Definition of Done + qualité UI/UX + qualité backend.
- `interface-contract-generator/` — générateur de contrats d'interface (PDF + DOCX brandés) depuis un markdown source.
- `docs/features/_template/` — squelette prêt à copier pour une nouvelle feature.

## Démarrage rapide (nouvelle feature)

1. Copier ce dossier `agent-ia/` à la racine du projet cible (ou le fusionner).
2. Dupliquer `docs/features/_template/` → `docs/features/<nom-feature>/`.
3. Suivre les playbooks dans l'ordre :
   - `playbooks/00-cadrage.md` → remplir le brief
   - `playbooks/01-design-uiux.md` → concevoir les écrans responsive
   - `playbooks/02-contrat-interface.md` → écrire le contrat + générer PDF/DOCX
   - `playbooks/03-implementation-front.md` → Angular/React
   - `playbooks/04-implementation-back.md` → Java/Python
   - `playbooks/05-tests-qualite.md` → tests + vérifications
   - `playbooks/06-doc-handover.md` → doc de fonctionnalité livrée
4. Ne considérer la feature “finie” que si `checklists/definition-of-done.md` est au vert.

## Générer un contrat d'interface (PDF + DOCX)

Source de vérité = le markdown du contrat (ex. `docs/features/<nom-feature>/contrat-interface.md`).

Par défaut, les documents sont générés avec la charte **Tarnagda Ismael (alias « Leamsi »)** — rouge signature `#FF0808` / rouge profond `#B31212`, noir `#080808` & blanc, couverture à bandeau rouge + fond blanc, logo officiel intégré : `--brand interface-contract-generator/assets/brand/leamsi.json` (charte détaillée dans `interface-contract-generator/references/brand-leamsi.md`). Pour la charte historique Synelia, utiliser `assets/brand/synelia.json`.

Dépendances à installer une fois : `pip install markdown pypdf playwright`, `playwright install chromium`, `npm install docx`.

```bash
# depuis la racine du projet
python3 interface-contract-generator/scripts/build_html.py \
  --md docs/features/<nom-feature>/contrat-interface.md \
  --brand interface-contract-generator/assets/brand/leamsi.json \
  --fonts-dir interface-contract-generator/assets/fonts/ \
  --outdir /tmp/contrat-build

python3 interface-contract-generator/scripts/render_pdf.py \
  --outdir /tmp/contrat-build \
  --brand interface-contract-generator/assets/brand/leamsi.json \
  --meta /tmp/contrat-build/meta.json \
  --out docs/features/<nom-feature>/contrat-interface.pdf

node interface-contract-generator/scripts/build_docx.js \
  --md docs/features/<nom-feature>/contrat-interface.md \
  --brand interface-contract-generator/assets/brand/leamsi.json \
  --fonts-dir interface-contract-generator/assets/fonts/ \
  --out docs/features/<nom-feature>/contrat-interface.docx
```

**Logo** : deux fichiers officiels sont utilisés par `leamsi.json` :
`interface-contract-generator/assets/brand/leamsi-logo.png` en couverture (opaque, blanc + rouge sur fond noir `#080808`, issu de `Leamsi-Docs/Leamsi_Logo.png`) et
`interface-contract-generator/assets/brand/leamsi-logo-header.png` en en-tête des pages (noir `#080808` + rouge `#FF0808` sur fond transparent, issu de `Leamsi-Docs/Leamsi_Logo_fond_blanc_transparent.png` → visible sur le fond blanc des pages, via `logo.headerPath`). Pour remplacer les logos, ajuster `logo.path`, `logo.headerPath`, `logo.widthMm` / `logo.heightMm` et `logo.headerWidthMm` / `logo.headerHeightMm` dans `leamsi.json`. Sans logo, le wordmark `TARNAGDA ISMAEL.` est utilisé en repli.

Conventions d'écriture du contrat : voir `interface-contract-generator/references/markdown-authoring-guide.md` (pas de numérotation manuelle des `##`, une ligne vide avant les listes).

## Skills inclus (vendored)

UI/UX : `impeccable`, `ui-ux-pro-max`, `refactoring-ui`, `ux-heuristics`, `web-typography`, `microinteractions`, `design-everyday-things`, `cro-methodology`, `storybrand-messaging`.
Ingénierie : `clean-code`, `clean-architecture`, `refactoring-patterns`, `working-with-legacy-code`, `pragmatic-programmer`, `domain-driven-design`, `system-design`, `ddia-systems`, `release-it`, `harness-audit`.
Produit/Doc : `technical-documentation`, `inspired-product`, `continuous-discovery`, `interface-contract-generator`.

Les skills `wondelai/*` proviennent de https://github.com/wondelai/skills (licence MIT, voir `.agents/skills/WONDELAI-LICENSE`). `ui-ux-pro-max` provient de https://github.com/nextlevelbuilder/ui-ux-pro-max-skill. `impeccable` provient de https://github.com/pbakaus/impeccable. Conserver les mentions de licence/attribution lors de la copie.
