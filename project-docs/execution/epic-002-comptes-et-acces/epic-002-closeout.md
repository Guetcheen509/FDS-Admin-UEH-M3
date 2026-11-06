---
created: 2026-11-06T15:25:00Z
updated: 2026-11-06T18:55:58Z
---

# Clôture de l'Epic 002 — epic-002-comptes-et-acces

**Workstream :** WS-01 Comptes et accès (et le contrôle d'accès des routes de WS-02 et WS-03)
**Statut :** 🟡 **Préparé, pas encore clos** — en attente des relectures (étape 1 de la procédure de clôture)
**Objectif :** chacun se connecte avec son vrai compte et ne voit que ce que son rôle permet.

Registre figé de ce que cet Epic a livré. Le détail, story par story, vit dans `EPIC_EXECUTION.md` et chaque `US-NNN.md`. Le comportement et l'implémentation sont consolidés dans `functional-specs/ws-func-01-comptes-et-acces.md` et `technical-specs/ws-tech-01-comptes-et-acces.md`. Le précédent est `epic-001-socle-et-squelette/epic-001-closeout.md`.

## User stories livrées

| User story | Titre | Spec | PR |
|---|---|---|---|
| US-006 | Inscription d'un étudiant | [US-006.md](US-006.md) | #15 |
| US-007 | Connexion, déconnexion et blocage | [US-007.md](US-007.md) | #17 |
| US-008 | Comptes du personnel par l'administrateur du système | [US-008.md](US-008.md) | #19 |
| US-009 | Contrôle d'accès sur toutes les routes | [US-009.md](US-009.md) | #21 |
| US-010 | Mot de passe oublié | [US-010.md](US-010.md) | #23 |

Les cinq stories sont **fusionnées et en production** (2026-11-06). **Aucune n'est encore « Terminé »** : la relecture par un autre membre manque, comme pour l'epic-001. L'epic-002 a été **ouvert avant la fermeture de l'epic-001**, par exception décidée par l'équipe (`PLAN.md`).

## Reste à faire avant la clôture (hors relectures)

- **Envoi réel des e-mails en production** (US-010, Must) : Render bloque SMTP (`reviews/02` F1) ; le code envoie désormais par l'API Brevo (ADR-013, PR #25), mais **la clé `BREVO_API_KEY` et l'expéditeur vérifié dans Brevo restent à poser par le capitaine**. Reporté à sa demande le 2026-11-06. Tant que ce n'est pas fait, « mot de passe oublié » répond normalement mais n'envoie rien. S'il n'est pas réglé avant le dépôt, ce point figure au rapport (« prévu vs réalisé »).

## Contributions aux autres Workstreams

**WS-02 et WS-03 (US-009).** Les routes construites au squelette reçoivent l'utilisateur connecté au lieu des utilisateurs émulés : soumission au nom de l'étudiant (ticket à son prénom), lecture limitée à ses demandes (404 sinon), file réservée au personnel, transitions réservées à l'agent, qui devient l'auteur dans l'historique ; le responsable lit sans agir. Les règles sont dans la BLL (`bll_access.require_role`, propriété vérifiée par `bll_lifecycle`). Les specs de WS-02 et WS-03 seront écrites à la clôture de l'epic-003, qui en construit le cœur.

**WS-04 Notifications (US-010).** L'envoi d'e-mails par SMTP Gmail (`dal/dal_email.py`) est posé ici pour le mot de passe oublié ; l'epic-003 le réutilisera pour les notifications de statut.

## Ce qui a changé en cours de route

- **Expéditeur des e-mails** : l'adresse personnelle du capitaine, au lieu d'un compte Gmail dédié (Q2, décision du 2026-11-06).
- **Données de test du squelette supprimées en production** par la migration `0004` (Q3).
- **Hachage** : condensé SHA-256 avant bcrypt, pour ne pas tronquer les mots de passe de plus de 72 octets (US-006).

## Règles sorties d'`epic-002-refinement.md`

| Règle | Document propriétaire |
|---|---|
| Q1 — jeton dans le `localStorage` | `SOLUTION_DESIGN.md` ADR-012 |
| Q2 — expéditeur : l'adresse du capitaine | `SOLUTION_DESIGN.md` ADR-013 (ADR-006 dépréciée), §4, §5 |
| Q3 — suppression des émulés | migration `0004` ; spec technique WS-01 |
| Q4 — écrans de compte au gabarit A.1 | `SOLUTION_DESIGN.md` ADR-011 ; spec fonctionnelle WS-01 |
| Q5 — blocage par compte, message identique | spec fonctionnelle WS-01 §2 |
| Q6 — pas de vérification de l'e-mail | spec fonctionnelle WS-01 §1 |
| Q7 — responsable en lecture seule | `PRD.md` §5 (déjà) ; spec fonctionnelle WS-01 §4 |
| Q8 — mot de passe du personnel au clavier | `README.md` ; spec technique WS-01 §3 |

## Suivi

*À compléter à la clôture effective :* Milestone `epic-002-comptes-et-acces` (n° 2) — 5 issues (#14, #16, #18, #20, #22), ouvertes jusqu'à la validation de chaque story ; puis fermeture du Milestone (étapes 2 et 7).
