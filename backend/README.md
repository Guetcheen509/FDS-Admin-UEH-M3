---
created: 2026-11-05T11:20:05Z
updated: 2026-11-05T11:21:34Z
---

# backend/ — API FastAPI (4 couches)

**Volontairement vide pour l'instant.** Les documents viennent avant le code (`git log --reverse` est vérifié par le professeur).

Ce dossier sera généré par le skill `scaffold-backend-service` une fois `PRD.md`, `NFR.md`, `SOLUTION_DESIGN.md` et `PLAN.md` remplis. Structure attendue :

```text
backend/
├── entities/   <- ent_*.py   (modèles SQLAlchemy)
├── dal/        <- dal_*.py   (accès aux données)
├── bll/        <- bll_*.py   (règles métier)
├── api/        <- routes + DTO (api/v1/dto/dto_*.py)
├── core/       <- config, exceptions, logging, middleware
└── tests/      <- dont tests/unit/test_architecture.py
```

Voir `project-docs/_ARCHITECTURE_EXPLAINED.md` partie 1.
