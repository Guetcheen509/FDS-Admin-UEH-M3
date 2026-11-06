---
created: 2026-11-06T22:58:00Z
updated: 2026-11-06T23:52:12Z
---

# Clôture de l'Epic 003 — epic-003-demandes-et-traitement

**Workstreams :** WS-02 Dépôt des demandes, WS-03 Traitement et cycle de vie, WS-04 Notifications
**Statut :** 🟡 **Préparé, pas encore clos** — en attente des relectures (étape 1 de la procédure de clôture)
**Objectif :** une demande réelle va de la soumission à la remise, avec tous ses cas d'erreur.

Registre figé de ce que cet Epic a livré. Le détail, story par story, vit dans `EPIC_EXECUTION.md` et chaque `US-NNN.md`. Le comportement et l'implémentation sont consolidés dans les paires `ws-func-02` / `ws-tech-02`, `ws-func-03` / `ws-tech-03` et `ws-func-04` / `ws-tech-04`. Le précédent est `epic-002-comptes-et-acces/epic-002-closeout.md`.

## User stories livrées

| User story | Titre | Spec | PR |
|---|---|---|---|
| US-011 | Carte d'étudiant et pièces jointes | [US-011.md](US-011.md) | #36 |
| US-012 | Rejet avec motif obligatoire | [US-012.md](US-012.md) | #37, assemblée par #41 |
| US-013 | Modifier et annuler sa demande | [US-013.md](US-013.md) | #39, assemblée par #41 |
| US-014 | Suppression des pièces à tout statut final | [US-014.md](US-014.md) | #40, assemblée par #41 |
| US-015 | E-mail à chaque changement de statut | [US-015.md](US-015.md) | #38, assemblée par #41 |

Les cinq stories sont **fusionnées et en production** (2026-11-06 ; routes `/reject` et `/cancel` vérifiées en ligne, migration `0006` passée). **Aucune n'est encore « Terminé »** : la relecture par un autre membre manque, comme pour les epics 001 et 002.

**Comment elles ont été construites.** US-012 à US-015 étaient confiées à EdiasP et wiycleph00, avec une version de secours du capitaine construite en parallèle (affinage § 4). À l'heure dite, aucune version des porteurs n'était poussée ; les quatre versions de secours ont été réunies sur `epic-003-integration` (PR #41), avec les branchements qu'aucune ne pouvait faire seule : le rejet et l'annulation effacent la carte (US-014) et envoient leur e-mail (US-015). Si un porteur livre plus tard une meilleure version, elle viendra dans une PR à part.

## Reste à faire avant la clôture (hors relectures)

- **Envoi réel des e-mails en production** : même point que l'epic-002 — `BREVO_API_KEY` et l'expéditeur vérifié restent à poser dans Render par le capitaine. Les notifications de statut (US-015) sont construites et testées, mais ne partent pas en production tant que ce n'est pas fait.
- **Essai de bout en bout dans le navigateur, en production** : une demande avec carte, rejetée, puis une autre menée jusqu'à la remise. Les écrans sont couverts par Vitest, pas encore par un essai à la main.

## Écarts par rapport à l'affinage

- ~~**Q3 — ligne « modifiée » dans l'historique : non construite.**~~ **Corrigé le 2026-11-06 : c'était faux.** La modification (US-013) **ajoute bien** une ligne d'historique Soumise → Soumise (`RequestRepository.update_submitted`), que l'historique affiche avec la mention « (modifiée) » (`StatusHistory.tsx`). L'erreur venait d'une lecture du code arrêtée deux lignes trop tôt, à la préparation de cette clôture ; elle a été trouvée en lisant le même fichier pour US-019. Q3 est donc construit comme décidé.
- **La modification n'envoie pas d'e-mail** : le statut ne change pas, et Q5 ne prévoit d'e-mail qu'à la soumission et aux changements de statut.

## Contributions aux autres Workstreams

**WS-00 Socle.** `tests/conftest.py` fournit désormais une carte de test (`card_upload`, `card_files`) ; toute nouvelle route de soumission doit l'envoyer. Le nettoyage entre tests efface `attachments`.

**Pour l'epic-004.** L'expiration (statut Expirée) doit passer par `bll_lifecycle.erase_on_entering` comme les autres statuts finaux, et par `_notify` pour l'e-mail. Le document final aura la nature `document_final`, qui n'est **jamais** effacée.

## Règles sorties d'`epic-003-refinement.md`

| Règle | Document propriétaire |
|---|---|
| Q1 — fichiers dans PostgreSQL (Neon) | `SOLUTION_DESIGN.md` ADR-014 (ADR-005 dépréciée) ; spec technique WS-02 §1 |
| Q2 — rejet depuis Reçue ou En traitement | `PRD.md` §6 capacité 9 ; spec fonctionnelle WS-03 §2 |
| Q3 — ce que permet une modification | spec fonctionnelle WS-02 §3 |
| Q4 — PDF/JPG/PNG, 4 Mo, 5 fichiers, type reconnu au contenu | spec fonctionnelle WS-02 §2 ; `ent_reference.py` |
| Q5 — e-mails à l'étudiant | spec fonctionnelle WS-04 |
| ADR-010 — effacement à tout statut final | `SOLUTION_DESIGN.md` ADR-010 (déjà) ; spec fonctionnelle WS-03 §3 |

## Suivi

*À compléter à la clôture effective :* Milestone `epic-003-demandes-et-traitement` (n° 3) — issues #27 à #31, ouvertes jusqu'à la validation de chaque story ; puis fermeture du Milestone (étapes 2 et 7).
