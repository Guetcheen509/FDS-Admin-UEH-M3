---
created: 2026-11-05T18:30:00Z
updated: 2026-11-06T02:15:54Z
---

# Affinage de l'Epic 001 — epic-001-socle-et-squelette

**Workstream :** WS-00 Socle technique, plus une tranche de WS-02 et de WS-03 pour le squelette ambulant
**Statut :** 🟡 Ouvert — lot de user stories proposé, **en attente de validation par l'équipe**
**Objectif** (`PLAN.md`) : une application presque vide mais **déployée**, où une demande traverse tout le système.

Tant que l'Epic est ouvert, ce fichier porte ses règles et ses questions ouvertes (`AGENTS.md` §7, exception bornée). À la clôture, chaque règle déménage dans le document propriétaire.

---

## 1. Périmètre, de bout en bout

À la fin de l'Epic :
1. `backend/` (FastAPI, quatre couches) et `frontend/` (React + TS, FSD) existent, et leurs contrôles d'architecture passent : `pytest tests/unit/test_architecture.py`, `npx steiger src`, `npm test`.
2. Chaque Pull Request déclenche la CI ; une PR dont un contrôle échoue ne peut pas être fusionnée.
3. L'application est **en ligne** : frontend sur Vercel, API sur Render, base sur Neon, déployés automatiquement à chaque fusion sur `main`.
4. Le **squelette ambulant** (cahier des charges §5) fonctionne en production : un étudiant émulé soumet une demande et reçoit un numéro de ticket ; un agent émulé la fait avancer jusqu'à Prête puis Remise ; l'étudiant voit le statut et l'historique.

**Hors de cet Epic** : authentification réelle (epic-002), pièces et carte d'étudiant, fichiers Supabase, e-mails, rejet, annulation, expiration (epic-003 et suivants).

## 2. Constats

Aucun code n'existe encore : les constats portent sur le poste de travail et sur les sources.

| # | Constat | Statut |
|---|---|---|
| E1-1 | Poste du capitaine : Python 3.11.9, Node 24.18, npm 11.16, Docker 29.6 ; `uv` et `psql` absents. | Constaté |
| E1-2 | Les cinq Milestones existent sur GitHub ; `epic-001-socle-et-squelette` est le n° 1, 0 issue ouverte. | Constaté |
| E1-3 | Le squelette du cahier des charges (§5) passe directement de Soumise à Prête. Notre machine à états (`PRD.md` §6) impose Soumise → Reçue → En traitement → Prête → Remise. | Écart — voir Q2 |
| E1-4 | Le cahier des charges écrit `POST /api/demandes` ; notre API est versionnée : `/api/v1/…` (`SOLUTION_DESIGN.md` §4). | Écart — on suit `SOLUTION_DESIGN.md` |
| E1-5 | **Calendrier** : le dépôt définitif est le **6 novembre 2026 à 23 h 59** (consignes du cours) ; le calendrier du cours prévoyait l'epic-001 début octobre. Il reste environ 30 heures pour cinq Epics. | **Risque majeur** — voir Q6 |

## 3. Questions ouvertes, avec recommandation

| # | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Qui crée les comptes Neon, Render, Vercel (et plus tard Supabase, Gmail) ? | **CHARLES Jean Guetcheen**, détenteur unique des comptes (`NFR.md` § Risques). Chacun se connecte avec GitHub, aucun mot de passe n'est partagé ni écrit dans le dépôt. Nécessaire pour US-003. | À valider |
| Q2 | Le squelette implémente-t-il la machine à états complète ou le raccourci Soumise → Prête du cahier ? | **La chaîne en avant complète** (Soumise → Reçue → En traitement → Prête → Remise), dans la BLL, avec refus de toute autre transition. Le rejet, l'annulation et l'expiration restent pour l'epic-003. Cela évite de réécrire la règle plus tard. | À valider |
| Q3 | Le numéro de ticket du squelette suit-il déjà le vrai format (`GLOSSARY.md`) ? | **Oui** : `FDS-` + 2 lettres du prénom + date + séquence est simple et ne bouge plus. L'étudiant émulé (« Étudiant #999 ») est un utilisateur de démonstration inséré par migration, supprimé à l'epic-002. | À valider |
| Q4 | Versions ? | ~~Node 22 LTS~~ | **Corrigé (2026-11-05, US-002)** : **Python 3.11** et **Node 24** partout (poste, CI, Vercel). Avec Node 22, la CI a refusé `package-lock.json` : il est écrit par npm 11 (Node 24), et npm 10 (Node 22) le lit autrement (`Missing: typescript@5.9.3 from lock file`). Une seule version de Node évite l'écart. |
| Q5 | Base de données en développement local ? | ~~PostgreSQL dans Docker~~ | **Décidé (2026-11-05)** par l'équipe : **pas de Docker** ; chaque développeur utilise la branche `dev` du projet Neon, jamais la branche de production. Porté par `SOLUTION_DESIGN.md` §11 et `README.md`. |
| Q6 | Avec le dépôt demain soir, comment tenir le périmètre ? | **Ne rien retirer en silence** (`AGENTS.md` §1). Livrer dans l'ordre du plan, déployer à chaque story, et justifier dans le rapport (« prévu vs réalisé ») tout ce qui ne tient pas. L'équipe doit le décider explicitement. | **À trancher par l'équipe** |
| Q7 | Qui relit les Pull Requests de cet Epic ? (définition du terminé, point 4) | Un membre autre que l'auteur | **Décidé (2026-11-06)** : `wiycleph00` et `EdiasP`, invités sur le dépôt → `PROJECT_WORKFLOW.md` § Suivi du travail. |
| Q8 | Les écrans suivent-ils les maquettes du cahier des charges ? | — | **Décidé (2026-11-05)** par l'équipe : oui, le PRD l'emporte en cas d'écart → `SOLUTION_DESIGN.md` ADR-011, `AGENTS.md` §4. Pour cet Epic : US-001 pose la charte (couleurs, typographie, coque de mise en page) ; US-004 et US-005 reprennent les maquettes A.2, A.3 et A.4 en version simplifiée. |

**Lot validé (2026-11-05)** : l'équipe a demandé la création d'US-001. Q1 à Q5 restent des recommandations appliquées par défaut tant que l'équipe ne les contredit pas ; Q6 et Q7 restent à trancher.

## 4. Lot de user stories, dans l'ordre de construction

| User story | Titre | Périmètre en une ligne | Dépend de |
|---|---|---|---|
| **US-001** | Structure du dépôt, scaffolds et contrôles d'architecture | `scaffold-backend-service` puis `scaffold-frontend-app` ; `.env.example` ; `test_architecture.py`, Steiger et Vitest passent en local ; route `GET /api/v1/health` | — |
| **US-002** | Intégration continue | Workflow GitHub Actions sur chaque PR : `pytest`, `npx steiger src`, `npm test` ; protection de `main` (PR et CI obligatoires) | US-001 |
| **US-003** | Premier déploiement | Base Neon, API sur Render (migrations Alembic au démarrage), frontend sur Vercel ; la page d'accueil affiche l'état de `/api/v1/health` en production ; secrets uniquement en variables d'environnement | US-001 |
| **US-004** | Squelette — soumission (flux A) | Tables `utilisateur`, `type_document`, `demande`, `historique_statut` (minimales) ; `POST /api/v1/demandes` par l'étudiant émulé ; numéro de ticket ; écran « Soumettre une demande » | US-001, US-003 |
| **US-005** | Squelette — traitement et obtention (flux B et C) | Liste des demandes pour l'agent émulé ; transitions en avant contrôlées par la BLL avec historique ; écran étudiant « Mes demandes » avec statut et historique, jusqu'à Remise | US-004 |

**Parallélisme** : US-002 et US-003 ne touchent pas les mêmes fichiers et peuvent être prises par deux membres en même temps, une fois US-001 fusionnée.

**Décidé (2026-11-05) — CI/CD d'abord.** L'équipe veut déployer en continu pendant qu'elle code : US-002 et US-003 se font **immédiatement après US-001**, avant US-004, et la définition du terminé de chaque story suivante inclut « en ligne en production ». Pour qu'US-003 ne bloque pas, les comptes Vercel, Render et Neon sont créés **pendant** la construction d'US-001 (Q1). Règle portée par `SOLUTION_DESIGN.md` §11.

---

*epic-001-refinement.md — ouvert le 2026-11-05.*
