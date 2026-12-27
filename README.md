# Kit agent-ia — Tarnagda Ismael (« Leamsi »)

Un dossier prêt à l'emploi pour travailler avec une IA sur un projet : elle suit
un ordre fixe (**cadrage → écrans → contrat → code → tests → doc**) et produit
des contrats d'interface en **PDF et Word** aux couleurs Leamsi.

> **En une phrase :** tu clones, tu lances `./scripts/installer.sh` une fois,
> puis `./scripts/generer-contrat.sh <ton-fichier.md>` autant de fois que tu
> veux. Le reste est expliqué ci-dessous, étape par étape.

## Étape 1 — Démarrer (une seule fois)

```bash
git clone https://github.com/Ismaeljean/-kit-agent-ia.git mon-projet
cd mon-projet
./scripts/installer.sh
```

Ce que fait chaque ligne :

| Commande | Ce qui se passe |
|---|---|
| `git clone ... mon-projet` | Télécharge le kit et crée le dossier `mon-projet` avec déjà un dépôt Git relié à GitHub. |
| `cd mon-projet` | Entre dans le dossier. |
| `./scripts/installer.sh` | Installe les outils du générateur dans `.venv/` et `.tools/` (deux dossiers techniques : ne pas les toucher, ils sont ignorés par Git). |

> **À ne pas faire :** `git init`, `git remote add`, `git branch -M`. Le `git clone`
> l'a déjà fait pour toi. C'était la cause des erreurs « ni ceci ni aucun de ses
> répertoires parents n'est un dépôt git ».

## Étape 2 — Vérifier que ça marche (30 secondes)

```bash
./scripts/generer-contrat.sh docs/features/_template/contrat-interface.md
```

Tu dois voir à la fin :

```text
PDF  : docs/features/_template/contrat-interface.pdf
DOCX : docs/features/_template/contrat-interface.docx
```

Les deux fichiers sont créés **à côté du `.md`**. Si tu veux le PDF seul, ajoute
`--pdf` ; le Word seul, `--docx`.

> **Si une erreur apparaît** (`No module named ...`, `Cannot find module 'docx'`),
> relance `./scripts/installer.sh` puis la commande de génération.

## Étape 3 — Personnaliser pour ton projet (3 réglages)

Tu n'as **pas** à modifier tout le kit. Seuls ces 3 endroits comptent :

**1. Le nom et les couleurs des documents**

```bash
mkdir -p assets/brand
cp interface-contract-generator/assets/brand/leamsi.json assets/brand/mon-projet.json
```

Ouvre `assets/brand/mon-projet.json` et change ce que tu veux : `brandName`,
`wordmark`, `alias`, `cover.signature`, les `colors`, et les chemins `logo.path`
(logo de couverture) / `logo.headerPath` (logo en haut des pages). Ensuite,
génère toujours avec `--brand assets/brand/mon-projet.json` :

```bash
./scripts/generer-contrat.sh docs/features/ma-feature/contrat-interface.md --brand assets/brand/mon-projet.json
```

Sans `--brand`, c'est la charte Leamsi qui est utilisée par défaut.

**2. Le titre de chaque document**

Les premières lignes du `.md` (entre `---`) contiennent `title`, `subtitle`,
`version`, `date`, `doc_type`… Change-les pour ton document.

**3. Les règles de ton projet dans `AGENTS.md`**

Ouvre `AGENTS.md`, mets le nom de ton projet en titre et remplace les commandes
d'exemple par **tes vraies commandes** (install, lint, test, build). Écris
uniquement des commandes que tu as déjà lancées toi-même et qui passent : c'est
comme ça que l'IA ne devine pas et ne te demande pas de corrections.

## Étape 4 — Travailler une feature

```bash
cp -r docs/features/_template docs/features/ma-feature
./scripts/generer-contrat.sh docs/features/ma-feature/contrat-interface.md
```

Puis avance **une étape par message** à l'IA — pas tout d'un coup :

| Ordre | À lire | Ce que tu obtiens | Ce que tu fais avant de continuer |
|---|---|---|---|
| 00 | `playbooks/00-cadrage.md` | `feature-brief.md` | Tu valides les critères et réponds aux questions |
| 01 | `playbooks/01-design-uiux.md` | Écrans + états (vide / chargement / erreur / succès) | Tu valides le design |
| 02 | `playbooks/02-contrat-interface.md` | `contrat-interface.md` + PDF/DOCX | Tu figes le contrat |
| 03 | `playbooks/03-implementation-front.md` | Code front | Lint + tests au vert |
| 04 | `playbooks/04-implementation-back.md` | Code back | Lint + tests au vert |
| 05 | `playbooks/05-tests-qualite.md` | `test-plan.md` + preuves | Tu relis les résultats |
| 06 | `playbooks/06-doc-handover.md` | `feature-doc.md` + `pr-checklist.md` | `checklists/definition-of-done.md` au vert |

> **Règle unique à retenir :** le contrat avant le code. Si une API change, on
> modifie `contrat-interface.md`, on régénère le PDF/DOCX, **puis** on modifie le
> code. Jamais l'inverse.

Pour écrire un contrat sans bug de mise en page : titres `##` sans numéro,
ligne vide avant chaque liste (voir
`interface-contract-generator/references/markdown-authoring-guide.md`).

## Étape 5 — Enregistrer sur GitHub

```bash
git add .
git commit -m "Ma première personnalisation"
git push -u origin main
```

Le `.gitignore` exclut déjà `.venv/`, `.tools/`, `node_modules/`, `__pycache__/`,
`.env` et les clés privées : rien de technique ne part sur GitHub.

## Aide mémoire

```bash
./scripts/installer.sh                                    # 1 fois seulement
./scripts/generer-contrat.sh <fichier.md>                 # PDF + DOCX
./scripts/generer-contrat.sh <fichier.md> --pdf           # PDF seul
./scripts/generer-contrat.sh <fichier.md> --docx          # Word seul
./scripts/generer-contrat.sh <fichier.md> --brand <json>  # autre charte
```

## Contenu du dossier

| Dossier / fichier | Rôle |
|---|---|
| `AGENTS.md` | Règles pour l'IA (à personnaliser) |
| `scripts/` | `installer.sh` + `generer-contrat.sh` |
| `README.md`, `GUIDE-UTILISATION.pdf` | Mode d'emploi court, version PDF imprimable |
| `playbooks/` | Les 7 étapes 00 → 06 |
| `checklists/` | Définition de « fini » + qualité UI et backend |
| `docs/features/_template/` | Modèles à copier pour chaque feature |
| `interface-contract-generator/` | Générateur, chartes (`leamsi.json`, `synelia.json`), logos, polices |
| `.agents/skills/` | 23 skills spécialisés (miroirs `.claude`, `.cursor`, `.codex`) |
