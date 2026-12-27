---
name: interface-contract-generator
description: "Génère des contrats d'interface API et documents techniques (endpoints, requêtes, réponses, codes d'erreur) sous forme de PDF et/ou .docx brandés, à partir d'un contenu markdown source. Utiliser ce skill dès que l'utilisateur demande un 'contrat d'interface', une 'spécification d'API', un 'document technique', un 'rapport', ou toute conversion d'un tel contenu markdown vers PDF/Word — même si l'utilisateur ne mentionne pas explicitement ce skill par son nom. Inclut la charte par défaut Tarnagda Ismael / « Leamsi » (rouge signature #FF0808 & rouge profond #B31212, noir #080808 & blanc, bandeau rouge + fond blanc, logo officiel intégré) et la charte Synelia (violet/magenta), sélectionnables via --brand, et fonctionne avec n'importe quelle autre charte via un fichier JSON. Gère aussi la génération de variantes (ex. version sans certaines sections)."
license: Proprietary
---

# Générateur de contrats d'interface

Produit des documents de contrat d'interface API (PDF brandé + `.docx`
natif, tous deux générés depuis la même source markdown) pour des
spécifications techniques multi-endpoints — le genre de document qui
décrit, pour chaque endpoint : URL, requête, réponse, champs, codes
d'erreur.

Ce skill encode un pipeline éprouvé sur plusieurs itérations réelles : la
V1 avait des bugs de numérotation de sections et de rendu qui ont demandé
plusieurs allers-retours à corriger. Suivre ce skill à la lettre — en
particulier les conventions markdown — évite de refaire ces erreurs.

## Workflow

### 1. Obtenir ou écrire le markdown source

Si l'utilisateur fournit déjà un `.md`, l'utiliser tel quel après l'avoir
adapté aux conventions ci-dessous (surtout : retirer toute numérotation
manuelle des titres `##`). Si le contenu vient d'ailleurs (échange de
messages, doc Word, notes brutes), le structurer en markdown en suivant
**impérativement** `references/markdown-authoring-guide.md` avant de
lancer la génération — ce guide documente les deux bugs de formatage
rencontrés en production (numérotation manuelle désynchronisée, listes
collées à un paragraphe) et comment les éviter dès l'écriture.

Structure attendue, dans l'ordre :
1. Frontmatter optionnel (`title`, `subtitle`, `version`, `date`, `format`,
   `auth`, `classification`, `doc_type`)
2. `## <Titre section>` pour chaque grande section numérotée automatiquement
   (conventions générales, puis un `##` par endpoint) — **jamais de numéro
   écrit à la main**
3. Une dernière section `## Annexe : ...` si besoin (jamais numérotée)

### 2. Choisir / adapter la configuration de marque

Deux chartes sont fournies, sélectionnables par `--brand` :

- `assets/brand/leamsi.json` — **par défaut** : Tarnagda Ismael (alias
  « Leamsi »), rouge signature `#FF0808` / rouge profond `#B31212` / noir
  `#080808` & blanc, couverture à bandeau rouge + fond blanc, logo officiel
  intégré (opaque fond noir en couverture, noir + rouge transparent en en-tête).
  Charte détaillée
  dans `references/brand-leamsi.md`.
- `assets/brand/synelia.json` — charte historique violet/magenta
  (`references/brand-synelia.md`), conservée pour les documents Synelia.

Pour toute autre charte, créer un nouveau fichier JSON sur ce modèle plutôt
que de modifier les existants — voir `assets/brand/leamsi.json` pour la
structure complète (`colors`, `fonts`, `footer`, `wordmark`, `alias`,
`cover.style`, `header`, `logo`, `numberSections`).

Tokens optionnels supportés par les 3 scripts (valeurs par défaut
rétrocompatibles) : `colors.border`, `info`, `infoBg`, `success`, `successBg`,
`error`, `errorBg`, `coverSub`, `coverLabel`, `code*Color`, `white`, `black`,
`logoPlate`, `numberSections` (désactive la numérotation auto des `##`),
`cover.style` (`"band"` ou `"full"`), `cover.topStripeMm`,
`cover.logoPlate`, `cover.signature`, `header.showLogo`, `header.logoPlate`,
`alias`.

Si la nouvelle charte demande des polices non présentes dans
`assets/fonts/`, les récupérer avec :
```bash
./scripts/fetch_fonts.sh <brand.json> assets/fonts/
```
(passe par npm/@fontsource — nécessite l'accès réseau à `registry.npmjs.org`).

**Logo** : renseigner `logo.path` (PNG/JPG/SVG) dans le JSON, avec
`logo.widthMm` / `logo.heightMm` pour la couverture et `logo.headerWidthMm` /
`logo.headerHeightMm` pour l'en-tête. `logo.headerPath` permet d'utiliser un
fichier distinct pour l'en-tête (ex. version noire + rouge sur fond blanc pour
Leamsi) ; à défaut, `logo.path` est utilisé. `cover.logoPlate` et `header.logoPlate`
posent le logo sur une pastille `colors.logoPlate` (inutile avec le logo opaque
de Leamsi, qui porte déjà son fond noir ; à réserver à un logo transparent sur
fonds contrastés). Le chemin est résolu depuis le répertoire de travail,
puis depuis le dossier du JSON. Le fichier est encodé en base64 dans
`cover.html`, le header PDF et le `.docx` (PNG/JPG ; SVG en PDF/HTML uniquement,
wordmark en repli dans Word). Si le fichier est absent, le wordmark est utilisé
sans erreur. Ne jamais télécharger un logo depuis un lien externe non autorisé —
demander le fichier en pièce jointe.

### 3. Générer le PDF

```bash
python3 scripts/build_html.py --md contrat.md --brand assets/brand/leamsi.json \
    --fonts-dir assets/fonts/ --outdir build/

python3 scripts/render_pdf.py --outdir build/ --brand assets/brand/leamsi.json \
    --meta build/meta.json --out Contrat.pdf
```

Dépendances Python : `markdown`, `playwright` (+ `playwright install
chromium` si pas déjà fait dans l'environnement), `pypdf`.

### 4. Générer le `.docx`

```bash
node scripts/build_docx.js --md contrat.md --brand assets/brand/leamsi.json \
    --fonts-dir assets/fonts/ --out Contrat.docx
```

Dépendance npm : `docx` (généralement préinstallé dans l'environnement —
si `require('docx')` échoue, `npm install docx`).

Le `.docx` est généré nativement (docx-js), **pas** une conversion depuis
le PDF — c'est un choix délibéré : ça donne un fichier éditable dans Word
avec une vraie structure (styles de titres, table des matières avec liens
internes, tableaux natifs), pas un PDF importé qui produirait des blocs
image ou du texte mal structuré.

### 5. Vérifier avant de livrer — obligatoire

Ne jamais livrer un PDF ou un `.docx` généré par ce pipeline sans l'avoir
visuellement inspecté d'abord. Le rendu HTML→PDF et le rendu docx→PDF
(pour vérification) ont chacun leurs pièges (page blanche en trop, bleed
qui ne couvre pas toute la couverture, liste qui n'en est pas une) qui ne
sont visibles qu'en regardant le résultat.

```bash
# PDF : rendre quelques pages clés en image
python3 -c "
from pdf2image import convert_from_path
for p in [1, 2, 3]:  # couverture, TOC, première section
    convert_from_path('Contrat.pdf', dpi=110, first_page=p, last_page=p)[0].save(f'check_p{p}.png')
"

# docx : convertir en PDF pour la même vérification — utiliser un nom de
# sortie DIFFÉRENT du PDF déjà généré à l'étape 3, sinon soffice l'écrase
# silencieusement (piège rencontré en testant ce skill : il ne renvoie pas
# d'erreur, il remplace juste le fichier existant).
python3 /mnt/skills/public/docx/scripts/office/soffice.py --headless --convert-to pdf Contrat_test.docx
```
Puis regarder les images produites (`view` tool) avant de présenter les
fichiers à l'utilisateur. Vérifier en particulier : la couverture couvre
bien toute la page (pas de bande blanche), la table des matières liste
bien toutes les sections dans le bon ordre, les listes à puces sont de
vraies listes (pas du texte avec des tirets), les blocs de code longs se
coupent proprement entre les pages.

### 6. Variantes (ex. version sans certaines sections)

Si l'utilisateur demande une variante (ex. "sans les API de X"), ne
jamais modifier le fichier source original en place. Copier le `.md`,
retirer les sections `##` concernées (du titre jusqu'au `##` suivant
exclu) et leur entrée dans la table des matières éventuelle, puis relancer
le pipeline complet sur la copie avec un nom de fichier de sortie distinct
(ex. `Contrat_sans_case.pdf`). Les scripts renumérotent automatiquement —
aucun ajustement manuel de numérotation n'est nécessaire après suppression
de sections, contrairement à l'ancienne méthode.

## Fichiers de ce skill

```
interface-contract-generator/
├── SKILL.md                              (ce fichier)
├── references/
│   ├── markdown-authoring-guide.md       (conventions source — À LIRE avant d'écrire le .md)
│   ├── brand-leamsi.md                   (charte Tarnagda Ismael / Leamsi, par défaut)
│   └── brand-synelia.md                  (charte Synelia historique)
├── scripts/
│   ├── build_html.py                     (md -> cover.html + content.html + fonts.css)
│   ├── render_pdf.py                     (html -> PDF fusionné, via Playwright)
│   ├── build_docx.js                     (md -> .docx natif, via docx-js)
│   └── fetch_fonts.sh                    (récupère des polices npm si besoin d'une nouvelle charte)
└── assets/
    ├── brand/leamsi.json                 (config de marque par défaut)
    ├── brand/leamsi-logo.png             (logo couverture : opaque fond noir)
    ├── brand/leamsi-logo-header.png      (logo en-tête : noir + rouge transparent sur fond blanc)
    ├── brand/leamsi-logo-transparent.png (variante blanche + rouge, fonds sombres uniquement)
    ├── brand/synelia.json                (config de marque historique)
    └── fonts/                            (Montserrat/Open Sans/JetBrains Mono pré-récupérées)
```

## Limites connues

- La coloration syntaxique dans les blocs de code est volontairement
  simple (chaînes, balises XML, nombres) — pas un vrai lexer par langage.
  Suffisant pour des payloads JSON/XML/curl, pas conçu pour du code source
  complexe.
- Le parseur markdown du `.docx` est un sous-ensemble minimal (titres,
  paragraphes, tableaux, listes à puces, blocs de code, citations) —
  pas de markdown imbriqué complexe (listes dans des tableaux, etc.).
- Pas de génération d'images/diagrammes — si le contrat a besoin de
  schémas d'architecture, les produire séparément (voir le skill
  Visualizer ou pptx/mockup) et les insérer manuellement.
