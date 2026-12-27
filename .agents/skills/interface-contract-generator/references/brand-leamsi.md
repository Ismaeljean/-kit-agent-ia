# Tarnagda Ismael (alias « Leamsi ») — Charte graphique

> Référence éditoriale et visuelle pour tous les documents générés au nom de
> Tarnagda Ismael. Les tokens machine sont encodés dans
> `assets/brand/leamsi.json`, consommé par `build_html.py`, `render_pdf.py` et
> `build_docx.js`. Sources : `Leamsi-Docs/LEAMSI_brand_sheet.pdf` et
> `Leamsi-Docs/Leamsi_Logo_transparent.png`.

## Identité

- **Wordmark** : `TARNAGDA ISMAEL.` (Montserrat Bold, point en rouge signature
  `#FF0808`)
- **Alias** : `Leamsi` — mention `LEAMSI` sous le wordmark en couverture, et
  « Tarnagda Ismael (Leamsi) » en pied de page
- **Logo de couverture** : `assets/brand/leamsi-logo.png` (1540 × 387 px,
  ratio 4:1, fond noir `#080808` intégré), recadré depuis
  `Leamsi-Docs/Leamsi_Logo.png`. Blanc + rouge `#FF0808` sur noir opaque, posé
  tel quel sur le bandeau rouge (`cover.logoPlate: false`).
- **Logo d'en-tête (haut des pages)** : `assets/brand/leamsi-logo-header.png`
  (585 × 146 px, ratio 4:1, fond transparent), recadré depuis
  `Leamsi-Docs/Leamsi_Logo_fond_blanc_transparent.png`. **Noir `#080808` +
  rouge `#FF0808` sur fond transparent**, conçu pour les fonds blancs : c'est
  celui qui est utilisé dans l'en-tête de chaque page via `logo.headerPath`,
  sans pastille (`header.logoPlate: false`).
- `assets/brand/leamsi-logo-transparent.png` (blanc + rouge transparent, issu de
  `Leamsi-Docs/Leamsi_Logo_transparent.png`) est conservé pour les fonds sombres
  uniquement. `Leamsi-Docs/Leamsi_Image.png` (visuel portrait) sert d'archive.
- En l'absence de fichier logo, le wordmark seul est utilisé en repli — aucune
  erreur de génération. Pour remplacer le logo, ajuster `logo.path`,
  `logo.widthMm`, `logo.heightMm`, `logo.headerWidthMm`, `logo.headerHeightMm`
  dans `leamsi.json`.

## Palette — Rouge signature, blanc & noir

La brand sheet officielle définit trois couleurs : **rouge signature `#FF0808`**,
**blanc `#FFFFFF`**, **noir `#080808`**. Pour les documents d'entreprise, le
rouge imprimé en grandes surfaces et en petit texte est assombri afin de
garantir la lisibilité :

| Rôle | Hex | Usage |
|---|---|---|
| Signature (accent) | `#FF0808` | Filet supérieur, filet sous le titre, barre basse, point du wordmark, bordure de pied de page, bordures d'alerte |
| Primaire | `#B31212` | Bandeau de couverture, titres `##`, bandeaux `###`, en-têtes de tableaux, filet d'en-tête, liens |
| Primaire sombre | `#7F1010` | Fond des blocs de code, `strong`, dégradé du bandeau |
| Primaire moyen | `#9E1010` | Séparateurs secondaires (DOCX) |
| Noir / pastille logo | `#080808` | Pastille du logo, texte du corps |
| Blanc | `#FFFFFF` | Fond dominant, texte sur rouge |
| Fond alterné | `#FFF5F5` | Lignes paires des tableaux, encadrés TOC et `code` inline |
| Bordure | `#EDD6D6` | Séparateurs de tableaux, métadonnées, signature |
| Texte secondaire | `#3A3438` | Sous-titres, libellés |
| Texte atténué | `#6E6A72` | Pied de page, libellés de métadonnées |
| Info | `#2B5B84` / `#EDF3F8` | Callouts informatifs |
| Succès | `#1B7F5A` / `#E8F6F0` | Callouts de confirmation |
| Attention | `#D97706` / `#FFF7ED` | Callouts `> **Attention :**`, `> **À confirmer :**` |
| Erreur | `#FF0808` / `#FDECEC` | Callouts bloquants |

**Règle clé** : le blanc reste majoritaire sur les pages de contenu ; le rouge
signature `#FF0808` est réservé aux filets, accents et marques, jamais au petit
texte sur fond blanc (contraste insuffisant). Les titres, liens et libellés en
rouge utilisent `#B31212`. En en-tête sur fond blanc, toujours le **logo noir +
rouge transparent** (`leamsi-logo-header.png`) ; sur le bandeau rouge de
couverture, le **logo opaque fond noir** (`leamsi-logo.png`).

## Typographie

- Titres `##` / `###` / couverture : **Montserrat** (500 / 600 / 700)
- Corps : **Open Sans** (400 / 600)
- Code : **JetBrains Mono** (400)
- Interlignage : 1,6 · Polices embarquées en base64 depuis `assets/fonts/`
  (aucune dépendance réseau à la génération).

## Composition

- **Couverture (`cover.style = "band"`)** : filet rouge signature de 3 mm en
  haut, bandeau rouge profond (~68 mm) avec logo opaque + wordmark blanc +
  `LEAMSI`, et `doc_type` en petites capitales ; puis fond blanc avec
  filet `#FF0808`, titre `#B31212`, sous-titre, tableau de métadonnées,
  signature « Tarnagda Ismael · Alias « Leamsi » » et barre `#FF0808` de 6 px
  en bas de page.
- **En-tête** : logo noir + rouge sur fond transparent (`leamsi-logo-header.png`)
  + wordmark à gauche, titre du document au centre, `v<version> · <date>` à
  droite, filet `#FF0808` 2 px.
- **Pied de page** : « Tarnagda Ismael (Leamsi) » à gauche, « Page X / N » au
  centre, « Confidentiel — usage interne » à droite, filet `#FF0808` 1 px.
- **Tableaux** : en-tête `#B31212` texte blanc, lignes zébrées `#FFF5F5` /
  `#FFFFFF`, bordure `#EDD6D6`.
- **Blocs de code** : fond `#7F1010`, texte clair `#FCECEC`, coloration
  chaînes/tags/nombres pilotée par le JSON.

## Ton éditorial

Expert (vocabulaire technique précis, pas de jargon gratuit), Clair
(phrases courtes, décisions explicites), Confiant (assertions directes),
Sobre (pas d'emojis, pas de superlatifs marketing). Français pour les
documents d'entreprise ; anglais uniquement si le document est destiné à une
équipe internationale, sans mélange dans un même paragraphe.

## À ne jamais faire

- Utiliser le violet / magenta de l'ancienne charte Synelia
- Utiliser le logo blanc + rouge transparent dans un en-tête sur fond blanc (invisible) : utiliser `leamsi-logo-header.png` (noir + rouge transparent)
- Mettre `#FF0808` en petit texte sur fond blanc (contraste)
- Utiliser un dégradé violet « tech startup » ou une couleur dominante bleue
- Produire un document sans en-tête ni pied de page institutionnel
- Laisser des valeurs de couleur codées en dur dans les scripts : tout passe
  par `leamsi.json`
