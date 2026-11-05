---
created: 2026-11-05T11:20:05Z
updated: 2026-11-05T18:49:59Z
---

# backend/ — API FastAPI (4 couches)

Généré par la compétence `scaffold-backend-service` (US-001). Lancement et contrôles : `README.md` à la racine.

```text
backend/
├── app/
│   ├── main.py          <- point d'entrée : middleware, CORS, routeur /api/v1
│   ├── core/            <- config (variables d'environnement), logging, exceptions
│   ├── entities/        <- ent_*.py : objets du domaine, sans SQLAlchemy ni FastAPI
│   ├── dal/             <- dal_*.py : accès aux données (SQLAlchemy), database.py
│   ├── bll/             <- bll_*.py : TOUTES les règles métier
│   └── api/v1/          <- routes ; dto/dto_*.py : formes d'entrée et de sortie (Pydantic)
├── alembic/             <- migrations
├── tests/unit/          <- dont test_architecture.py (sens des dépendances, préfixes)
└── tools/crap_report.py <- score CRAP par fonction (radon + coverage.py)
```

Sens des dépendances : `api → bll → dal → entities` ; `core` est utilisable par tous. Voir `project-docs/_ARCHITECTURE_EXPLAINED.md` partie 1.

## Variables d'environnement

| Variable | Rôle | Exemple local |
|---|---|---|
| `DATABASE_URL` | Base PostgreSQL (branche `dev` de Neon en local, branche principale en production) | voir `.env.example` |
| `ENVIRONMENT` | `development` ou `production` (désactive `/docs`) | `development` |
| `LOG_LEVEL` | Niveau de journalisation | `DEBUG` |
| `CORS_ORIGINS` | Origines du frontend autorisées, séparées par des virgules | `http://localhost:5173` |
