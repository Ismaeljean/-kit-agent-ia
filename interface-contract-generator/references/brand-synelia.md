# Synelia — Design System & Charte Graphique

> Référence officielle pour tous les documents générés au nom du Groupe Synelia.
> Fondé en 2013 · Abidjan, Côte d'Ivoire · synelia.tech

Ce fichier est la charte graphique complète fournie par l'utilisateur.
Les tokens (couleurs, polices, espacements) qui en sont extraits sont
encodés dans `assets/brand/synelia.json`, consommé directement par les
scripts. Ce document sert de référence en langage naturel pour les règles
qui ne sont pas (ou pas entièrement) capturées dans le JSON — ton
éditorial, règles de non-conformité, structure de template.

## Palette de couleurs

Primaires : Violet `#4B2882` (signature — en-têtes, overlays, couvertures),
Magenta `#C0297A` (accent ponctuel — jamais en fond large), Blanc
`#FFFFFF`, Presque noir `#1C1C2E` (texte).

Secondaires : Violet sombre `#2D1557`, Violet moyen `#6B3FA0`, Gris clair
`#F5F4F8`, Gris moyen `#9A90A8`, Gris foncé `#3D3550`, Succès `#00C48C`,
Alerte `#FF6B35`, Erreur `#E63946`.

Règle clé : ne jamais utiliser violet + magenta à égale proportion — l'un
domine (violet), l'autre accentue (magenta).

## Typographie

- H1/H2/H3 : Montserrat (Bold 700 / SemiBold 600 / Medium 500)
- Corps : Open Sans (Regular 400 / SemiBold 600)
- Code : JetBrains Mono (Regular 400)
- Interlignage par défaut : 1.6
- Jamais plus de 2 familles typographiques dans un même document
- Jamais Arial, Roboto, Inter, ou System-UI en contexte Synelia

## Composants

- Tableaux : en-tête fond `#4B2882` texte blanc, lignes zébrées
  `#F5F4F8`/`#FFFFFF`, bordure `1px solid #9A90A8`
- Callouts : Info (bordure `#00AEEF`, fond `#E8F7FD`), Succès (`#00C48C`/
  `#E6FAF4`), Attention (`#FF6B35`/`#FFF3EE`), Critique (`#E63946`/
  `#FDECEA`)
- En-tête de document : logo à gauche (max 40px/1.5cm), titre centré
  (Montserrat Bold, violet), date/référence à droite, séparateur 2px
  `#4B2882`
- Pied de page : gauche "Groupe Synelia — synelia.tech", centre pagination
  "Page X / N", droite mention de confidentialité, séparateur 1px `#C0297A`

## Ton éditorial

Expert (vocabulaire technique précis, pas de jargon gratuit), Confiant
(assertions directes), Accessible (vulgarisation possible sans
condescendance), Ancré (références Côte d'Ivoire / Afrique de l'Ouest
quand pertinent), Sobre (pas d'emojis en contexte formel).

Français pour les documents institutionnels/clients ; anglais pour la
documentation technique internationale (API, DevOps, SOC). Pas de mélange
dans un même paragraphe.

## À ne jamais faire

- Utiliser du bleu (`#003B8E`, `#00AEEF`) comme couleur dominante — les
  couleurs Synelia sont violet et magenta (le bleu `#00AEEF` reste
  autorisé uniquement pour les callouts "Info", cas déjà encodé dans le
  skill)
- Utiliser Arial, Roboto, Inter, System-UI
- Dégradés violets génériques "tech startup"
- Documents sans en-tête ni pied de page institutionnel
- Plus de 3 couleurs de texte dans un même document
- Tableaux sans alternance de lignes

## Logo — statut au moment de la création de ce skill

Aucun fichier logo Synelia n'a pu être récupéré (domaine `synelia.tech`
non joignable depuis l'environnement d'exécution ; les images envoyées
par l'utilisateur en pièce jointe sont arrivées vides à deux reprises). Le
skill utilise par défaut un wordmark texte stylé ("SYNELIA.", Montserrat
Bold, point en magenta) en couverture et en en-tête.

**Si un fichier logo est disponible pour une utilisation future** (PNG/SVG
fourni en pièce jointe directe, pas un lien), demander confirmation du
placement puis l'intégrer à la place du wordmark dans `cover.html` (image
`<img>` en base64, comme les polices) et dans le `header_template` de
`render_pdf.py` / le header docx. Mettre à jour `assets/brand/synelia.json`
avec le chemin du fichier pour les générations suivantes.
