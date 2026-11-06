---
created: 2026-11-06T01:59:00Z
updated: 2026-11-06T01:59:51Z
---

# Clôture de l'Epic 001 — epic-001-socle-et-squelette

**Workstream :** WS-00 Socle technique (plus une tranche de WS-02 et de WS-03 pour le squelette ambulant)
**Statut :** 🟡 **Préparé, pas encore clos** — en attente des relectures (étape 1 de la procédure de clôture)
**Objectif :** une application presque vide mais **déployée**, où une demande traverse tout le système.

Registre figé de ce que cet Epic a livré. Le détail, story par story, vit dans `project-docs/execution/EPIC_EXECUTION.md` et dans chaque `US-NNN.md` — non dupliqué ici. Le comportement et l'implémentation de WS-00 sont consolidés dans `functional-specs/ws-func-00-socle-technique.md` et `technical-specs/ws-tech-00-socle-technique.md`.

## User stories livrées

| User story | Titre | Spec | PR |
|---|---|---|---|
| US-001 | Structure du dépôt, scaffolds et contrôles d'architecture | [US-001.md](US-001.md) | #2 |
| US-002 | Intégration continue | [US-002.md](US-002.md) | #4 |
| US-003 | Premier déploiement | [US-003.md](US-003.md) | #6, #7 |
| US-004 | Squelette — soumission d'une demande | [US-004.md](US-004.md) | #9 |
| US-005 | Squelette — traitement et suivi | [US-005.md](US-005.md) | #11 |

Les cinq stories sont **fusionnées et en production** (https://fds-admin-ueh-m3.vercel.app). Le parcours complet — soumettre, traiter jusqu'à Remise, suivre — a été joué en production par le capitaine le 2026-11-06. **Aucune n'est encore « Terminé »** : la relecture par un autre membre (définition du terminé, point 4) manque ; les coéquipiers `wiycleph00` et `EdiasP` ont été invités sur le dépôt le 2026-11-06.

## Contributions aux autres Workstreams

Un coin de chacun, pas un sujet entier : un paragraphe ici plutôt qu'une paire de spécifications qui se lirait comme complète (`functional-specs/README.md`).

**WS-02 Dépôt des demandes (US-004).** Soumission par un **étudiant émulé**, sans authentification ni fichiers : choix du type parmi trois (Relevé de notes avec année obligatoire dans la liste du glossaire, Attestation, Certificat MPC-II ; année refusée pour les autres types), numéro de ticket au format du glossaire avec la **date d'Haïti**, statut Soumise et première ligne d'historique. API : `GET /document-types`, `GET /study-years`, `POST /requests` ; refus métier en 422 avec un message en français. Écran « Nouvelle demande » (maquette A.2). L'epic-003 y ajoute la carte d'étudiant, les pièces, la modification et l'annulation ; l'epic-002 remplace l'étudiant émulé par l'étudiant connecté.

**WS-03 Traitement et cycle de vie (US-005).** Machine à états réduite à la **chaîne en avant** — Soumise → Reçue → En traitement → Prête → Remise, une étape à la fois — dans `bll/bll_lifecycle.py` ; tout le reste en 409 ; transition conditionnelle contre les clics simultanés ; historique en ajout seul avec l'auteur. Un **agent émulé** fait avancer. Écrans « Demandes à traiter » (maquette A.4) et « Mes demandes » (maquette A.3), rafraîchis toutes les 30 s. L'epic-003 ajoute rejet avec motif, annulation et remise réelle ; l'epic-004 l'expiration.

## Ce qui a changé en cours de route

- **Docker abandonné** pour la base locale (branche `dev` de Neon) — décision de l'équipe, `SOLUTION_DESIGN.md` §11.
- **Node 24 partout**, au lieu de Node 22 en CI — `reviews/01` F1.
- **Base Neon créée par l'intégration Vercel**, le compte Neon du capitaine étant géré par Vercel — `US-003.md`.
- **Photo du campus en fond de toutes les pages** et maquettes comme référence de design — `SOLUTION_DESIGN.md` ADR-011.
- **CI/CD dès la fin d'US-001** à la demande de l'équipe — `SOLUTION_DESIGN.md` §11.

## Suivi

*À compléter à la clôture effective :* Milestone `epic-001-socle-et-squelette` (n° 1) — 5 issues (#1, #3, #5, #8, #10), encore ouvertes : les PR les citaient avec « Ferme #N », que GitHub ne reconnaît pas (seuls les mots-clés anglais `Closes` / `Fixes` ferment une issue). Elles seront fermées à la main à la validation de chaque story, puis le Milestone fermé (étapes 2 et 7).
