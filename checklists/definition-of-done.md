# Definition of Done (DoD)

Une feature est **DONE** uniquement si tout est coché.

## Fonctionnel
- [ ] Critères d'acceptation du brief tous validés.
- [ ] Cas limites et erreurs gérés (pas seulement le happy path).

## UI/UX (si front)
- [ ] Responsive vérifié (mobile + tablette + desktop), pas de scroll horizontal.
- [ ] États couverts : chargement, vide, erreur, succès.
- [ ] Accessibilité de base : labels, focus visible, contraste, clavier (voir `uiux-responsive-a11y.md`).

## API / Contrat
- [ ] Contrat d'interface à jour (md source) et PDF/DOCX régénérés si changement.
- [ ] Implémentation front & back conforme au contrat (succès + erreurs).

## Qualité code
- [ ] Code lisible, nommage clair, pas de code mort/commenté en masse.
- [ ] Pas de secret/credential en dur ; config via env/config.
- [ ] Lint/format passent.

## Tests
- [ ] Tests unitaires ajoutés/mis à jour (front et/ou back selon périmètre).
- [ ] Tests intégration/API ou e2e sur le parcours critique.
- [ ] Suite de tests existante au vert.

## Documentation & handover
- [ ] `feature-doc.md` rédigée (comment ça marche, comment tester, limites).
- [ ] ADR/notes de décision si un choix structurant a été fait.
- [ ] Un autre dev peut reprendre la feature avec la doc + le contrat.
