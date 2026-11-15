---
created: 2026-09-08T17:38:40Z
updated: 2026-11-15T13:22:36Z
---

# AGENTS.md — FDS_ADMIN-UEH

Instructions persistantes pour tout agent IA (et tout humain) qui reprend ce dépôt. Résumé **dérivé** des documents de `project-docs/` : en cas de désaccord, c'est le document canonique (§7) qui a raison, et ce fichier qui doit être corrigé.

## 1. Le projet

**FDS Admin** (module M3, cours GL-EN3-2026, équipe Neural Squad) : une application web où un étudiant de la Faculté des Sciences (UEH) soumet une demande administrative — relevé de notes, attestation, Certificat MPC-II — avec sa carte d'étudiant, reçoit un numéro de ticket et suit son avancement sans se déplacer ; les agents administratifs la traitent, le responsable administratif supervise. Le produit, ses règles et son périmètre sont dans `project-docs/PRD.md` — ne pas les déduire d'ailleurs.

**Périmètre contractuel** : Must + Should + Could de `PRD.md` §6 ; seul le Won't Have (`PRD.md` §13) est exclu. Un élément non livré doit être justifié, jamais retiré en silence.

## 2. Carte des dossiers

```text
FDS_ADMIN-UEH/
├── README.md, AGENTS.md, CLAUDE.md
├── project-docs/            <- tout document sur la construction du projet (§7)
│   ├── execution/           <- EPIC_EXECUTION.md + un dossier epic-NNN-slug/ par Epic (US-NNN.md)
│   ├── functional-specs/  technical-specs/   <- par Workstream, remplis quand une story est livrée
│   ├── reviews/  learnings/ <- fichiers numérotés NN-nom.md
│   ├── templates/user-story.md
│   └── exploration/         <- cahier des charges du Projet 1 et consignes du cours : SOURCES BRUTES, jamais citées comme décision
├── backend/                 <- API FastAPI : app/{core,entities,dal,bll,api}/, alembic/, tests/, tools/ (crap_report.py ; manage_staff.py, le script de l'administrateur du système)
├── frontend/                <- React + TS en FSD : src/{app,pages,entities,shared}/ (widgets/ et features/ naîtront au besoin), tests/{pure,rendered}/
├── .githooks/               <- estampille updated: (activer : git config core.hooksPath .githooks)
├── .github/workflows/       <- ci.yml (contrôles de chaque PR, dont la construction des images), cd-vm.yml (déploiement sur la VM après la CI de main), rollback.yml, expire.yml (tâche quotidienne)
├── render.yaml              <- Blueprint Render de l'API (déploiement continu)
├── deploy/                  <- compose de production et script de déploiement de la VM Proxmox de la Fac (US-028)
├── db/                      <- Dockerfile de la base PostgreSQL (Docker local et VM)
├── docker-compose.yml       <- base + API + site en conteneurs sur le poste local
└── .claude/skills/          <- les neuf compétences du kit
```

Les scaffolds ont été posés par US-001 ; comment le socle est construit (contrôles, CI, déploiement, migrations) : `project-docs/technical-specs/ws-tech-00-socle-technique.md`. Le frontend ne pré-crée aucune couche FSD : une couche naît avec la première story qui en a besoin (`entities/` est née avec US-005).

## 3. Pile technique

Voir `project-docs/SOLUTION_DESIGN.md` §5 (pile), §4 (composants), §11 (déploiement), §14 (ADR-001 à 014). Ne pas recopier ici.

## 4. Conventions

**Architecture — non négociable, vérifiée automatiquement :**
- Backend : une couche n'importe que vers le bas (`api → bll → dal → entities`). **Toute règle métier vit dans la BLL** — machine à états, motif de rejet obligatoire, expiration, droits d'accès — jamais dans une route ni dans le frontend. Contrôle : `pytest tests/unit/test_architecture.py`.
- Frontend : FSD, aucun import vers le haut, aucune slice sœur, passage obligatoire par `index.ts`. Contrôle : `npx steiger src`.
- **Tout écran suit les maquettes du cahier des charges** (Annexe A, `project-docs/exploration/cahier-des-charges-projet1/images/image-08.png` à `image-12.png`) ; si une maquette contredit le PRD, le PRD l'emporte (`SOLUTION_DESIGN.md` ADR-011).
- Chaque contrôle d'accès est fait **côté serveur** : jeton (401) → rôle (403) → propriété de la ressource (404).

**Nommage** : les tableaux de `project-docs/_ARCHITECTURE_EXPLAINED.md` Partie 4 s'appliquent tels quels (Python, TypeScript/React, documents). En plus, propres à ce projet :
- Fichiers backend préfixés par couche : `ent_*.py`, `dal_*.py`, `bll_*.py`, `api/v1/dto/dto_*.py`.
- **Horodatages stockés en UTC**, toujours.
- Statuts en code : `soumise`, `recue`, `en_traitement`, `prete`, `remise`, `rejetee`, `annulee`, `expiree`. Rôles en code : `etudiant`, `agent`, `responsable`.
- Prose en français ; chemins, noms de fichiers et identifiants de code en anglais (sauf les valeurs métier ci-dessus).
- **« Agent » seul désigne l'agent administratif** (la personne) ; l'assistant de code s'écrit « agent IA » (`GLOSSARY.md`).
- Le vocabulaire du domaine (ticket, statut, carte, expiration, archivage, purge…) a **une seule définition**, dans `GLOSSARY.md`.

**Git et suivi du travail** (`project-docs/PROJECT_WORKFLOW.md`) :
- Une branche par story : `us-NNN-<slug>`. Pas de commit direct sur `main` à partir de l'epic-001.
- **Chaque message de commit cite `US-NNN`** (sauf les commits de documentation hors story).
- Suivi sur GitHub : une Issue par story, un Milestone par Epic (titre = nom du dossier), tableau Projects « FDS_ADMIN-UEH » n° 3. Détails dans `CLAUDE.md`.
- Une story n'est **terminée** qu'avec la définition du terminé de `PROJECT_WORKFLOW.md` (cas d'erreur testés, CRAP < 30, CI verte, relecture par un autre membre, `US-NNN` dans les commits, notes de réalisation, `EPIC_EXECUTION.md` à jour, déployé).

**Documents** :
- Frontmatter YAML `created` / `updated` en UTC sur chaque markdown ; **ne jamais éditer `updated:` à la main** — le hook le fait.
- `reviews/` et `learnings/` : `NN-nom.md`, numéro attribué une fois, jamais réattribué. Les `learnings/` du projet commencent à `04`.
- Une review s'écrit **au moment** où une croyance se révèle fausse, pas à la fin.

## 5. Confidentialité et secrets

- Les cartes d'étudiant, relevés et documents finaux sont des **données personnelles** : jamais publics, jamais dans les journaux, jamais dans le dépôt, jamais servis sans vérification du droit d'accès (`NFR.md` § Sécurité, § Conformité — référence RGPD).
- **Aucun secret dans le dépôt** : clé JWT, chaîne de connexion Neon, clé Brevo, mot de passe SMTP vivent dans les variables d'environnement (Vercel, Render, GitHub). `.env` est ignoré par git ; seul `.env.example` (sans valeurs) est commité.
- Ne jamais journaliser un mot de passe, un jeton ou le contenu d'un fichier.

## 6. Ordre de lecture

**Reprise rapide** — « quelle est la prochaine story ? » :
1. `project-docs/execution/EPIC_EXECUTION.md` — l'Epic ouvert et le statut de chaque story ; la prochaine story est la première non terminée de l'Epic ouvert, dans l'ordre de ses dépendances.
2. Si aucun Epic n'y est encore ouvert : `project-docs/PLAN.md` § Prochaines étapes immédiates.
3. Le fichier `US-NNN.md` de la story, puis l'éventuel `epic-NNN-refinement.md` de l'Epic ouvert.
4. La compétence `get-work-status` fait ce parcours en lecture seule.

**Orientation complète** (première session) : `PRD.md` → `NFR.md` → `SOLUTION_DESIGN.md` → `PLAN.md` → `GLOSSARY.md` → `PROJECT_WORKFLOW.md` → `_ARCHITECTURE_EXPLAINED.md`.

## 7. Renvois — quel document fait foi pour quoi

| Sujet | Document canonique |
|---|---|
| Ce qu'est le produit, pour qui, son périmètre, ses capacités et priorités | `project-docs/PRD.md` (§6 capacités, §7 interdits, §13 hors périmètre) |
| Niveau de qualité chiffré, risques, dépendances | `project-docs/NFR.md` |
| Workstreams `WS-NN`, architecture, données, authentification, déploiement, ADR | `project-docs/SOLUTION_DESIGN.md` |
| Epics, leur ordre, la prochaine action | `project-docs/PLAN.md` |
| Statut courant des stories | `project-docs/execution/EPIC_EXECUTION.md` |
| Sens d'un mot | `project-docs/GLOSSARY.md` |
| Façon de travailler, définition du terminé, suivi GitHub | `project-docs/PROJECT_WORKFLOW.md` |
| Structure du code et nommage | `project-docs/_ARCHITECTURE_EXPLAINED.md` |
| Format d'une user story | `project-docs/templates/user-story.md` |
| Consignes et barème du cours | `project-docs/exploration/consignes-prof/` (référence, pas décision) |

**Où va une règle quand un travail en produit une :**

| Ce que le constat s'est révélé être | Où va la règle |
|---|---|
| ce qu'est le produit, ou pour qui il est | `PRD.md` |
| un niveau de qualité, un risque, une dépendance | `NFR.md` |
| une décision ou une contrainte d'architecture | `SOLUTION_DESIGN.md`, sous forme d'ADR |
| notre façon de travailler, ou ce que « terminé » veut dire | `PROJECT_WORKFLOW.md` |
| comment un Workstream se comporte / est construit | sa paire de specs fonctionnelle / technique |
| ce que veut dire un mot | `GLOSSARY.md` |
| quelque chose qu'aucune session ne doit rater | ce fichier |
| une pratique transposable à un autre projet | `learnings/` |
| rien au-delà de la correction elle-même | elle reste dans la review, qui est alors complète |

**Une règle ne vit jamais uniquement dans une review**, et une review n'est jamais une lecture obligatoire pour faire le travail. **Seule exception, bornée** : tant qu'un Epic est ouvert, ses règles et questions ouvertes vivent dans `project-docs/execution/epic-NNN-*/epic-NNN-refinement.md`, nommé depuis `EPIC_EXECUTION.md` ; à la clôture de l'Epic, elles déménagent dans le document propriétaire.

## 8. Ce qu'un agent IA ne doit pas faire

- Écrire du code avant que la story correspondante existe et ait été affinée (compétence `user-story`, procédure d'affinage).
- Déplacer une capacité vers le Won't Have, ou retirer un cas d'erreur pour faire passer une démo.
- Inventer une réponse de produit : si un document ne tranche pas, demander à l'équipe et consigner la réponse dans le document propriétaire.
- Fermer un Epic sans sa paire de specs fonctionnelle / technique remplie.
- Pousser en force (`push --force`) sur `main`.
