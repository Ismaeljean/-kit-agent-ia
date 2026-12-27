# 06 — Documentation de fonctionnalité & handover

**Objectif** : qu'un autre dev comprenne, exécute, teste et modifie la feature sans vous.

## Actions
1. Remplir `templates/feature-doc.md` dans `docs/features/<nom-feature>/`.
2. Contenu minimum :
   - contexte/problème et ce que fait la feature (et ce qu'elle ne fait pas) ;
   - parcours utilisateur + captures/écrans (ou description précise) ;
   - endpoints concernés + lien vers le contrat (PDF/DOCX/md) ;
   - modèle de données / config / variables d'env ajoutées ;
   - comment lancer et tester (commandes exactes) ;
   - cas limites connus et décisions (liens ADR si besoin) ;
   - dettes/limites connues.
3. Relire comme si vous étiez nouveau sur le projet : est-ce actionnable ? (skill `technical-documentation`).
4. Mettre à jour le changelog/notes de release si le projet en a un.

## Sortie (gate)
- [ ] `feature-doc.md` complété et relu.
- [ ] Contrat à jour et lié.
- [ ] Un dev tiers peut comprendre et tester la feature avec la doc seule.

## Skill
- `technical-documentation`.
