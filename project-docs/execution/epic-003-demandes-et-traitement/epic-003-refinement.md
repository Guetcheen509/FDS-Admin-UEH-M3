---
created: 2026-11-06T18:58:00Z
updated: 2026-11-06T19:11:16Z
---

# Affinage de l'Epic 003 — epic-003-demandes-et-traitement

**Workstreams :** WS-02 Dépôt des demandes, WS-03 Traitement et cycle de vie, WS-04 Notifications
**Statut :** 🟡 Ouvert le 2026-11-06 — lot de stories, décisions et **répartition validés par le capitaine le 2026-11-06**
**Objectif** (`PLAN.md`) : une demande réelle va de la soumission à la remise, avec tous ses cas d'erreur.

Tant que l'Epic est ouvert, ce fichier porte ses règles et ses questions ouvertes (`AGENTS.md` §7).

---

## 1. Périmètre — capacités Must du PRD §6

| # | Capacité | Où en est-on |
|---|---|---|
| 3 | Soumettre avec pièces et **carte d'étudiant obligatoire** | Soumission sans fichiers (US-004) — **les fichiers manquent** |
| 4 | **Modifier** sa demande tant qu'elle est Soumise | Rien |
| 5 | **Annuler** sa demande tant qu'elle est Soumise | Rien |
| 6 | Suivre : statut, historique, **motif de rejet** | Statut et historique (US-005) — **le motif manque** |
| 8 | Faire avancer : Reçue → En traitement → Prête | Fait (US-005, US-009) |
| 9 | **Rejeter, motif obligatoire** (depuis Reçue) | Rien |
| 10 | Enregistrer la remise | Fait (US-005) |
| 11 | **E-mail** à chaque changement de statut | L'envoi existe (US-010, Brevo) ; **aucune notification de statut** |

Plus la règle **ADR-010** : à tout statut final (Remise, Rejetée, Annulée, Expirée), les fichiers de carte et de pièces sont supprimés du stockage, la trace reste.

**Hors de cet Epic** : e-mails enrichis, expiration, document final, tableau de bord (epic-004, Should).

## 2. Constats (lecture du code au 2026-11-06)

| # | Constat | Statut |
|---|---|---|
| E3-1 | Aucune table de fichiers ; aucune route n'accepte de fichier (`POST /requests` est en JSON). La table `Piece` du `SOLUTION_DESIGN.md` §6 reste à créer. | Constaté |
| E3-2 | **Aucun stockage de fichiers n'est en place** : ni compte Supabase, ni clé (ADR-005). C'est une nouvelle dépendance externe, comme Brevo — voir Q1. | Constaté — **bloquant** |
| E3-3 | `NEXT_STATUS` (`bll_lifecycle.py`) ne connaît que la chaîne en avant ; le rejet, l'annulation et l'expiration s'y ajoutent. La table `requests` n'a pas de colonne de motif. | Constaté |
| E3-4 | `dal/dal_email.py` envoie déjà (Brevo, SMTP en repli) ; **en production, la clé Brevo n'est pas encore posée** (`epic-002-closeout.md`) : les notifications de cet Epic ne partiront qu'après. | Constaté |
| E3-5 | Les droits (`bll_access.require_role`, propriété en 404) sont en place : chaque nouvelle route s'y branche. | Constaté |
| E3-6 | **Calendrier** : dépôt ce soir (6 novembre, 23 h 59, heure d'Haïti). Les coéquipiers n'ont encore rien construit ; `wiycleph00` n'a pas accepté son invitation. | **Risque majeur** |

## 3. Questions ouvertes, avec recommandation

| # | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Où stocker la carte et les pièces ? | **Dans PostgreSQL (Neon)**, derrière une seule classe de la DAL, plutôt que Supabase : aucun compte ni clé de plus à créer ce soir. Volume tenable : 30 demandes par mois × 2 fichiers × 4 Mo au plus ≈ 240 Mo par mois au pire, ramenés à presque rien par la suppression à chaque statut final (ADR-010) ; l'offre gratuite de Neon donne 0,5 Go. Supabase reste possible plus tard en ne changeant que cette classe. **C'est un changement de l'ADR-005** : nouvel ADR-014 si validé. | **Décidé (2026-11-06)** — Neon → `SOLUTION_DESIGN.md` ADR-014 (ADR-005 dépréciée) |
| Q2 | Depuis quels statuts l'agent peut-il rejeter ? | **Reçue et En traitement.** Le PRD §6 dit « depuis Reçue », mais le §3 fait vérifier les pièces pendant le traitement ; rejeter une demande En traitement évite de la bloquer. Jamais depuis Prête ni un statut final. | **Décidé (2026-11-06)** — Reçue et En traitement → `PRD.md` §6 capacité 9 |
| Q3 | Qu'est-ce qu'une modification permet ? | Changer le **type**, l'**année** et **remplacer des pièces** (dont la carte), tant que la demande est Soumise ; le **ticket ne change pas** ; une ligne « modifiée » s'ajoute à l'historique (statut inchangé). | Retenu par défaut (2026-11-06), l'équipe peut le contredire |
| Q4 | Formats et tailles | PDF, JPG, PNG ; **4 Mo** par fichier (`NFR.md`) ; au plus **5 fichiers** par demande, dont une carte. Le type est vérifié sur le contenu (signature du fichier), pas sur le nom. | Retenu par défaut (2026-11-06), l'équipe peut le contredire |
| Q5 | Qui reçoit un e-mail, et quand ? | L'**étudiant**, à chaque transition (Reçue, En traitement, Prête, Remise, Rejetée avec le motif, Annulée), en tâche d'arrière-plan. Pas d'e-mail à la soumission par l'étudiant lui-même ? **Si : un accusé de réception avec le ticket** (PRD §3, étape 2). | Retenu par défaut (2026-11-06), l'équipe peut le contredire |

## 4. Lot de user stories et répartition proposée

| User story | Titre | Périmètre en une ligne | Dépend de | Proposé à |
|---|---|---|---|---|
| **US-011** | Carte d'étudiant et pièces jointes | Table `attachments`, dépôt multipart (carte obligatoire, PDF/JPG/PNG ≤ 4 Mo), consultation par l'agent et l'étudiant propriétaire, formulaire de la maquette A.2 | — | **Capitaine** (+ agent IA) |
| **US-012** | Rejet avec motif obligatoire | Colonne `rejection_reason`, transition vers Rejetée depuis Q2, motif dans l'historique et sur « Mes demandes », champ et bouton de la maquette A.4 | — | **EdiasP** |
| **US-013** | Modifier et annuler sa demande | Tant que Soumise : modifier (Q3) et annuler (Annulée) ; 409 ensuite ; boutons sur « Mes demandes » | US-011 (pour remplacer les pièces) | **EdiasP** |
| **US-014** | Suppression des pièces à tout statut final | ADR-010 : à Remise, Rejetée, Annulée, les fichiers sont effacés dans la même opération, la trace « supprimée le … » reste | US-011, US-012 | **wiycleph00** |
| **US-015** | E-mail à chaque changement de statut | Accusé de réception à la soumission et e-mail à chaque transition (Q5), en arrière-plan, contenu sans données sensibles | — | **wiycleph00** |

**Répartition révisée et validée par le capitaine (2026-11-06).** Une story chacun ne faisait qu'environ 5 % du code du projet : trop peu pour une contribution individuelle visible (consignes, Partie 7). Chaque coéquipier porte donc **deux stories liées**, une **relecture** et une **part de documentation** :

| | EdiasP | wiycleph00 | Capitaine (+ agent IA) |
|---|---|---|---|
| Stories | US-012, US-013 | US-015, US-014 | US-011, coordination |
| Relectures | stories de l'epic-001 | stories de l'epic-002 | PR des coéquipiers |
| Documentation | rapport « ce que les revues ont révélé » + `learnings/04-…` | rapport « prévu vs réalisé » + `learnings/05-…` | le reste du rapport |

**Règle de construction en parallèle (décidée par le capitaine le 2026-11-06).** Pour ne pas dépendre de l'avancement des coéquipiers à la veille du dépôt, le capitaine et l'agent IA construisent **aussi** US-012 à US-015, sur des branches `us-NNN-…-capitaine` ouvertes en **PR brouillon**, jamais fusionnées avant l'**heure limite : 21 h, heure d'Haïti, le 6 novembre** (02 h UTC le 7). Avant cette heure, la PR du coéquipier est prioritaire si elle est verte et correcte (relue par le capitaine) ; la version de secours est alors fermée sans être fusionnée. Après cette heure, la version de secours est fusionnée et la PR du coéquipier fermée avec un commentaire. **Le tableau des contributions du rapport dit qui a écrit la version retenue** ; une tentative non retenue y figure comme telle.

**Ordre de construction** : US-011, US-012 et US-015 en parallèle → US-013 et US-014 (qui s'appuient sur US-011).

**Comment un coéquipier construit sa story** : cloner le dépôt, `git config core.hooksPath .githooks`, suivre le `README.md` (démarrage local) ; branche `us-NNN-<slug>` ; lire `AGENTS.md`, puis sa `US-NNN.md` ; respecter les contrôles (`pytest`, `npx steiger ./src`) ; ouvrir une PR qui cite `Refs #N` ; le capitaine relit et fusionne.

---

*epic-003-refinement.md — ouvert le 2026-11-06.*
