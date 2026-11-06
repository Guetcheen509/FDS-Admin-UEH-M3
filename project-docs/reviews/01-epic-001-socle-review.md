---
created: 2026-11-05T18:55:00Z
updated: 2026-11-06T01:59:32Z
---

# 01 — Revue de l'epic-001 (socle et squelette)

Ce que nous croyions en ouvrant l'epic-001, et ce que la construction a démenti. Une entrée par constat, ajoutée au moment où il apparaît.

| # | Ce que nous croyions | La preuve que c'était faux | L'affirmation corrigée | Où va la règle | Statut |
|---|---|---|---|---|---|
| F1 | Node 22 LTS en CI et Node 24 en local sont interchangeables (`epic-001-refinement.md` Q4). | Première exécution de la CI d'US-002 (run 42088994757) : `npm ci` refuse `package-lock.json` avec `Missing: typescript@5.9.3 from lock file`. Le fichier est écrit par npm 11 (Node 24) ; npm 10 (Node 22) résout autrement une dépendance de pair. | **Une seule version de Node partout : Node 24** (poste, CI, Vercel). Le fichier de verrouillage dépend de la version de npm. | `epic-001-refinement.md` Q4, puis `SOLUTION_DESIGN.md` §5 à la clôture de l'Epic | Corrigé dans US-002 |
| F2 | Docker fournirait la base PostgreSQL locale (`epic-001-refinement.md` Q5). | Le démon Docker n'était pas lancé sur le poste, et l'équipe a demandé en cours d'US-001 à s'en passer. | Pas de Docker : la base locale est la branche `dev` du projet Neon. | `SOLUTION_DESIGN.md` §11 (fait) | Décidé |
| F3 | Le kit fournit `tests/unit/test_architecture.py` avec les scaffolds. | `scaffold-backend-service` n'en contient aucun gabarit ; seul `_ARCHITECTURE_EXPLAINED.md` en donne l'esquisse. | Le test est écrit par le projet (US-001), et il a été vu échouer sur une violation volontaire avant d'être cru. | Rien de plus : la correction suffit | Clos |
| F4 | Une fonction `(entrée, fetchImpl = fetch)` peut servir telle quelle de `mutationFn` à TanStack Query. | US-004 : les tests de la page « Nouvelle demande » échouaient ; TanStack Query v5 appelle `mutationFn(variables, contexte)`, et le contexte prenait la place de `fetchImpl`. | Toujours envelopper : `mutationFn: (input) => submitRequest(input)` ; même règle pour `queryFn` (déjà le cas). | Rien de plus : la correction suffit (le motif est visible dans le code) | Corrigé dans US-004 |
| F5 | « Ferme #N » dans une PR ferme l'issue à la fusion. | Préparation de la clôture (2026-11-06) : les issues #1, #3, #5, #8 et #10 sont restées ouvertes après la fusion de leurs PR ; GitHub ne reconnaît que les mots-clés anglais (`Closes`, `Fixes`, `Resolves`). | Sans effet ici, et même souhaitable : une story n'est « Terminé » qu'après relecture, donc l'issue se ferme à la main à la validation. | `PROJECT_WORKFLOW.md` § Suivi du travail (à confirmer par l'équipe) | Constaté |
