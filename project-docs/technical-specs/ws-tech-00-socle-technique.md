---
created: 2026-11-06T01:59:00Z
updated: 2026-11-15T13:22:36Z
---

# WS-00 — Socle technique : spécification technique

**Ce que couvre ce document.** Comment le socle livré par l'epic-001 est construit, au 2026-11-06. Le comportement est dans `functional-specs/ws-func-00-socle-technique.md` et n'est pas répété ici. **Point de départ** : tout WS-00 a été construit par l'epic-001 ; la tâche quotidienne GitHub Actions (ADR-007) n'existe pas encore.

## 1. Versions — une seule par outil, partout

| Outil | Version | Où elle est fixée |
|---|---|---|
| Python | 3.11 | `backend/pyproject.toml` (`>=3.11`), `.github/workflows/ci.yml`, `render.yaml` (`PYTHON_VERSION=3.11.9`) |
| Node | 24 | `frontend/package.json` (`engines`), `ci.yml` |

**Ne pas redescendre Node à 22** : `package-lock.json` est écrit par npm 11 (Node 24) et npm 10 le refuse (`reviews/01-epic-001-socle-review.md` F1).

## 2. Contrôles d'architecture

**Backend — `backend/tests/unit/test_architecture.py`** (écrit par le projet : le kit n'en fournit pas). Il lit les imports de chaque fichier de `app/` avec `ast` et vérifie :
- chaque fichier appartient à une couche (`core`, `entities`, `dal`, `bll`, `api`) ou est `main.py` ;
- le sens des imports : `entities` sans `dal`/`bll`/`api`/SQLAlchemy/FastAPI/Pydantic ; `dal` sans `bll`/`api`/FastAPI/Pydantic ; `bll` sans `api`/SQLAlchemy/FastAPI/Pydantic ; `api` sans SQLAlchemy ni `entities` ; `core` n'importe aucune couche ;
- personne n'importe `api` sauf `main.py` ;
- préfixes : `entities/ent_*`, `dal/dal_*` (sauf `database.py`, et la table `dal_tables.py` suit la règle), `bll/bll_*`, `api/v1/dto/dto_*`.

Vu échouer sur une violation volontaire avant d'être cru. **Une règle nouvelle s'ajoute ici le jour où elle devient vraie** (`_ARCHITECTURE_EXPLAINED.md` partie 1).

**Frontend — Steiger** (`frontend/steiger.config.js`, règles FSD recommandées) : `npx steiger ./src`. Vu échouer sur `fsd/forbidden-imports`. Couches présentes : `app`, `pages`, `entities` (depuis US-005), `shared`. `tests/pure/no-dom.test.ts` vérifie que les tests de `tests/pure/` n'importent ni React ni Testing Library. `tsconfig.test.json` met `tests/` sous le vérificateur de types (sinon `npm run build` ne lit pas les tests).

## 3. Score CRAP

`backend/tools/crap_report.py` : `CRAP(f) = CC² × (1 − couverture/100)³ + CC`, complexité par **radon** (`cc_visit`), couverture par fonction depuis `coverage json` (lignes exécutées parmi les lignes exécutables de la fonction). Sortie : toutes les fonctions (`--all`) ou celles ≥ 30 ; code de sortie 1 si une fonction atteint 30. Reproduire :

```bash
cd backend
python -m coverage run -m pytest
python -m coverage json -o coverage.json
python tools/crap_report.py --all
```

## 4. Intégration et déploiement continus — `ci.yml` puis `cd-vm.yml`

**CI — `.github/workflows/ci.yml`**, déclenchée sur toute Pull Request et sur chaque push sur `main` ; une nouvelle poussée annule l'exécution précédente de la même branche. C'est le seul pipeline dont dépendent la protection de `main` et Render.

| Job | Étapes |
|---|---|
| `backend` | `pip install -e ".[dev]"` → `coverage run -m pytest` (dont l'architecture) → rapport CRAP dans le résumé du job, puis échec à 30 |
| `frontend` | `npm ci` → `npx steiger ./src` → `npm test` → `npm run lint` (oxlint) → `npm run build` (`tsc -b` + Vite) |
| `images` (×3 : `backend`, `frontend`, `db`) | Après `backend` et `frontend`. Construit chaque image avec Buildx (cache GitHub Actions), **sans la publier** : prouve que les Dockerfiles marchent avant la fusion (US-028) |

**CD — `.github/workflows/cd-vm.yml`** (US-028, ADR-015), déclenché par `workflow_run` quand la CI de `main` se termine en succès (ou à la main) :

| Job | Étapes |
|---|---|
| `publish` (×3) | Recompile le commit testé (`workflow_run.head_sha`) depuis le cache de la CI et publie sur `ghcr.io/guetcheen509/fds-admin-ueh-m3/<service>`, étiquettes `<sha>` et `latest`. Le site est construit avec `VITE_API_URL` = variable de dépôt `VM_API_URL` (défaut `http://192.168.20.17:8000`) |
| `deploy-vm` | Runner `[self-hosted, proxmox]` (VM `devops2`), `concurrency: deploy-vm`, environnement GitHub `vm-proxmox`. Lance `deploy/deploy.sh` : connexion à ghcr.io avec le `GITHUB_TOKEN` (`packages: read`), `docker compose -p fds-admin … pull` puis `up -d --remove-orphans`, attente de `/api/v1/health` (2 min), nettoyage des seules images du dépôt, déconnexion. Étape en `continue-on-error` : un échec sur la VM devient un avertissement et un résumé, jamais un contrôle rouge |

**Pourquoi deux pipelines** : Render (« After CI checks pass ») ne déploie que si **tous** les contrôles du commit réussissent (documentation Render, vérifiée le 2026-11-15). Le CD de la VM démarre après la CI et ne passe jamais au rouge pour une panne de la VM : il ne peut donc pas bloquer Render ni Vercel. `rollback.yml` (manuel) relance `deploy/deploy.sh` avec le SHA d'une version précédente, dans la même file `deploy-vm`. `.github/actionlint.yaml` déclare l'étiquette `proxmox` pour actionlint.

**Protection de `main`** (réglée par l'API GitHub, US-002) : contrôles `backend` et `frontend` obligatoires et `strict` (PR à jour avec `main`), appliquée aux administrateurs, ni push forcé ni suppression. **Pas encore de relecture obligatoire** : à activer quand les coéquipiers ont accepté leur invitation.

## 5. Déploiement

| Composant | Configuration en code | Réglé dans le tableau de bord (jamais dans le dépôt) |
|---|---|---|
| API, Render | `render.yaml` (Blueprint) : service `fds-admin-api`, région Virginia, racine `backend/`, `pip install .`, démarrage `alembic upgrade head && uvicorn …`, santé `/api/v1/health`, `autoDeployTrigger: checksPass` | `DATABASE_URL` (connexion **directe** Neon, `DATABASE_URL_UNPOOLED`), `CORS_ORIGINS` (`https://fds-admin-ueh-m3.vercel.app`) |
| Frontend, Vercel | `frontend/vercel.json` : build Vite, sortie `dist`, toute route → `index.html` | Racine `frontend`, `VITE_API_URL` = `https://fds-admin-api.onrender.com` (publique : incluse dans le site) |
| Base, Neon | — | Base `neon-coquelicot-door`, AWS US East 1, créée par l'intégration Vercel **sans** être connectée au projet Vercel |
| VM Proxmox de la Fac (US-028, ADR-015) | `deploy/docker-compose.prod.yml` (projet `fds-admin` : site 8081, API 8000, base sans port publié, volume `fds-admin_db-data`, limites mémoire), `deploy/deploy.sh`, `backend/Dockerfile`, `frontend/Dockerfile` + `nginx.conf`, `db/Dockerfile` | `~/fds-admin/.env` sur la VM (`POSTGRES_PASSWORD`, `JWT_SECRET`, `CORS_ORIGINS`, `FRONTEND_URL`… ; modèle `deploy/.env.example`) ; runner `devops2-proxmox` dans `~/actions-runner-fds`. Mise en place : `project-docs/guides/proxmox-vm-setup.md` |

`app/core/config.py` convertit l'URL `postgresql://` de Neon vers le pilote `postgresql+psycopg://` (psycopg 3). `ENVIRONMENT=production` coupe `/docs` et `/openapi.json`. CORS : origines lues dans `CORS_ORIGINS`, séparées par des virgules.

## 6. Base de données et migrations

- Migrations Alembic dans `backend/alembic/versions/`, écrites à la main (`0001` tables du squelette et données de départ, `0002` agent émulé), appliquées au démarrage de Render. `alembic/env.py` importe `app.dal.dal_tables` pour connaître les tables.
- **Tests** : `backend/tests/conftest.py` pose `DATABASE_URL` sur un fichier SQLite temporaire **avant** tout import de `app/`, puis exécute les vraies migrations ; chaque test repart sans demande. `test_migrations.py` monte et descend la migration sur une base vierge.
- **Développement local** : pas de Docker ; la branche `dev` de Neon, ou un fichier SQLite (`DATABASE_URL=sqlite:///./local-dev.db`, ignoré par git). **Ou**, depuis US-028, `docker compose up --build` à la racine (base PostgreSQL en conteneur ; identifiants dans le `.env` de la racine, modèle `.env.example`).

## 7. Frontend — la coque

- `shared/ui/AppShell` pose l'image de fond (`public/images/campus-fds.webp`, déclarée dans `shared/config`), le voile, le panneau latéral et l'en-tête ; `shared/ui/Card` pour tout contenu posé sur le fond.
- Couleurs : jetons Tailwind 4 dans `app/styles/index.css` (`navy-900` `#0b2447`, `navy-700` `#133a75`, `navy-600` `#2e4668`, `primary` `#2f6fde`, `accent` `#8fb4ff`, `surface` `#f4f7fc`, `ink`, `muted`, `success`, `danger`), relevés au pixel sur les maquettes ; aucune valeur hexadécimale dans un composant.
- `shared/api/http.ts` : client mince ; toute réponse en erreur devient une `ApiError` dont le message est le `detail` de l'API (ou un message générique). Les DTO du serveur sont traduits à la frontière (`snake_case` → `camelCase`) et ne quittent jamais `shared/api`.
- **TanStack Query** : toujours envelopper l'appel (`mutationFn: (x) => f(x)`) — passer `f` directement lui donne le contexte de TanStack en second argument (`reviews/01` F4).
- `.claude/launch.json` lance l'API (sur SQLite) et le frontend pour une vérification dans le navigateur.
