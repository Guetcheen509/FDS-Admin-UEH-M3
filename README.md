---
created: 2026-11-05T11:20:05Z
updated: 2026-11-05T13:49:38Z
---

# FDS_ADMIN-UEH — M3 FDS Admin (Neural Squad)

Plateforme de suivi des demandes administratives de la FDS-UEH : un étudiant soumet sa demande (relevé de notes, attestation, certificat…), reçoit un numéro de ticket et suit son avancement ; les agents administratifs font évoluer le statut (soumise → reçue → en traitement → prête → remise, ou rejetée).

> Le produit est défini dans [`project-docs/PRD.md`](project-docs/PRD.md) — ce README ne le recopie pas.

**Équipe** : CHARLES Jean Guetcheen *(capitaine)* · JOSPEPH Wiycleph · PIERRE Rose Sona Ediasqua
**Cours** : GL-EN3-2026, Projet 2 — consignes dans [`project-docs/exploration/consignes-prof/`](project-docs/exploration/consignes-prof/03_LancementProjet2_GL2026.md)

## Arborescence

```text
FDS_ADMIN-UEH/
├── README.md            <- ce fichier : ce qu'est le projet, comment le lancer
├── AGENTS.md            <- instructions persistantes pour les agents (écrit en DERNIER)
├── CLAUDE.md            <- import mince de AGENTS.md
├── project-docs/        <- TOUT document sur la construction du projet (PRD, NFR, SOLUTION_DESIGN, PLAN…)
├── backend/             <- API FastAPI en 4 couches (généré par le skill scaffold-backend-service)
├── frontend/            <- React + TS en Feature-Sliced Design (généré par scaffold-frontend-app)
├── .githooks/           <- estampille `updated:` dans les markdowns à chaque commit
└── .claude/skills/      <- les neuf skills du kit
```

## Démarrer (chaque collaborateur, une seule fois)

Prérequis : Git, Python 3.11+, Node 20+, VS Code.

```bash
git clone https://github.com/Guetcheen509/FDS-Admin-UEH-M3.git FDS_ADMIN-UEH
cd FDS_ADMIN-UEH
git config core.hooksPath .githooks
```

La dernière commande est **obligatoire sur chaque clone** : sans elle, les dates `updated:` ne bougent pas et le professeur le vérifie.

## Lancer l'application

*À compléter après les scaffolds (backend puis frontend) — ils ne sont générés qu'une fois `PRD`, `NFR`, `SOLUTION_DESIGN` et `PLAN` remplis.*

## Déploiement

Frontend sur Vercel · API sur Render / Railway / Fly · PostgreSQL managé (Neon ou Supabase). Les URL de production seront listées ici.

## Méthode de travail

1. Lire [`project-docs/_ARCHITECTURE_EXPLAINED.md`](project-docs/_ARCHITECTURE_EXPLAINED.md).
2. Remplir dans l'ordre : `PRD` → `NFR` → `SOLUTION_DESIGN` → `PLAN` → `GLOSSARY` → `PROJECT_WORKFLOW` (prompt : [`STARTER_PROMPT.md`](STARTER_PROMPT.md), ou skill `bootstrap-project-docs`).
3. Écrire `AGENTS.md` / `CLAUDE.md`, puis les Epics et user stories (`US-NNN` dans chaque message de commit).
