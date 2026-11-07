---
created: 2026-11-05T11:20:05Z
updated: 2026-11-07T00:32:50Z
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

Prérequis : Git, Python 3.11+, Node 24+, VS Code. **Docker n'est pas nécessaire.**

```bash
git clone https://github.com/Guetcheen509/FDS-Admin-UEH-M3.git FDS_ADMIN-UEH
cd FDS_ADMIN-UEH
git config core.hooksPath .githooks
```

La dernière commande est **obligatoire sur chaque clone** : sans elle, les dates `updated:` ne bougent pas et le professeur le vérifie.

## Lancer l'application

Deux terminaux. **API** (http://localhost:8000, documentation sur `/docs`) :

```bash
cd backend
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[dev]"   # macOS / Linux : .venv/bin/python
cp .env.example .env                              # puis renseigner DATABASE_URL (branche « dev » de Neon)
.venv/Scripts/python -m uvicorn app.main:app --reload
```

**Frontend** (http://localhost:5173) :

```bash
cd frontend
npm install
npm run dev
```

**Base de données** : pas de PostgreSQL local. Chaque développeur utilise la **branche `dev` du projet Neon** (jamais la branche de production) ; sa chaîne de connexion va dans `backend/.env`, qui n'est jamais commité. Tant qu'aucune table n'existe (avant US-004), l'API démarre même sans base.

**Contrôles** (ceux de la CI) :

```bash
cd backend && .venv/Scripts/python -m pytest                       # dont tests/unit/test_architecture.py
cd backend && .venv/Scripts/python -m coverage run -m pytest && .venv/Scripts/python -m coverage json -o coverage.json && .venv/Scripts/python tools/crap_report.py
cd frontend && npx steiger ./src && npm test && npm run build
```

## Déploiement

Frontend sur Vercel · API sur Render · PostgreSQL sur Neon — déploiement continu à chaque fusion sur `main` (`project-docs/SOLUTION_DESIGN.md` §11). 

| Composant | Adresse de production |
|---|---|
| Application (frontend, Vercel) | https://fds-admin-ueh-m3.vercel.app |
| API (Render) | https://fds-admin-api.onrender.com — santé : `/api/v1/health` |

L'API gratuite s'endort après 15 minutes sans visite : le premier chargement peut prendre jusqu'à une minute. **Avant une démonstration, ouvrir `/api/v1/health` pour la réveiller.**

**Secrets à poser à la main** (jamais dans le dépôt) :

| Secret | Où | À quoi il sert |
|---|---|---|
| `BREVO_API_KEY` | Render → Environment | Envoi des e-mails (ADR-013) |
| `CRON_TOKEN` | Render → Environment **et** GitHub → Settings → Secrets and variables → Actions, **même valeur** | Tâche quotidienne d'expiration (`.github/workflows/expire.yml`, US-017). Générer une valeur aléatoire, par exemple `python -c "import secrets; print(secrets.token_urlsafe(32))"` |

La tâche quotidienne se lance aussi à la main : GitHub → Actions → « expiration-quotidienne » → Run workflow.

## Administrateur du système : comptes du personnel

Aucun écran de l'application ne crée un compte d'agent ou de responsable (`project-docs/PRD.md` §9). L'administrateur du système le fait avec un script, depuis `backend/` :

```bash
.venv/Scripts/python -m tools.manage_staff create --role agent --first-name Marie --last-name Pierre --email marie@exemple.com
.venv/Scripts/python -m tools.manage_staff create --role responsable --first-name Paul --last-name Jean --email paul@exemple.com
.venv/Scripts/python -m tools.manage_staff set-password --email marie@exemple.com
```

- Le mot de passe est **demandé au clavier, deux fois, sans s'afficher** ; il n'est jamais passé en argument.
- `set-password` sert au départ d'un agent : l'ancien mot de passe ne marche plus, et le compte est débloqué s'il l'était.
- **En production**, le script agit sur la base désignée par `DATABASE_URL` : mettre la chaîne Neon de **production** dans `backend/.env` le temps de l'opération, puis remettre celle de développement. Ne jamais commiter `.env`.

## Méthode de travail

1. Lire [`project-docs/_ARCHITECTURE_EXPLAINED.md`](project-docs/_ARCHITECTURE_EXPLAINED.md).
2. Remplir dans l'ordre : `PRD` → `NFR` → `SOLUTION_DESIGN` → `PLAN` → `GLOSSARY` → `PROJECT_WORKFLOW` (prompt : [`STARTER_PROMPT.md`](STARTER_PROMPT.md), ou skill `bootstrap-project-docs`).
3. Écrire `AGENTS.md` / `CLAUDE.md`, puis les Epics et user stories (`US-NNN` dans chaque message de commit).
