---
created: 2026-11-05T11:20:05Z
updated: 2026-11-05T18:49:59Z
---

# frontend/ — React + TypeScript (Feature-Sliced Design)

Généré par la compétence `scaffold-frontend-app` (US-001). Lancement et contrôles : `README.md` à la racine.

```text
src/
├── main.tsx           <- monte <App />, rien d'autre
├── app/               <- providers, routeur, styles (jetons de la charte dans styles/index.css)
├── pages/home/        <- page d'accueil provisoire (état de l'API)
└── shared/            <- api (client HTTP), config (environnement), lib, ui (AppShell, Card)
tests/
├── pure/              <- sans DOM ni React
└── rendered/          <- avec Testing Library
```

Les couches `entities/`, `features/` et `widgets/` ne sont **pas** pré-créées : chacune naît avec la première story qui en a besoin (sinon `npx steiger src` signale des slices vides).

**Design** : tout écran suit les maquettes du cahier des charges (`project-docs/SOLUTION_DESIGN.md` ADR-011). La coque `AppShell` pose la photo du campus en fond (`public/images/campus-fds.webp`) sous un voile bleu nuit ; le contenu va dans des `Card` blanches. Couleurs : jetons `navy-*`, `primary`, `accent`, `surface`, `ink`, `muted` — jamais de valeur hexadécimale dans un composant.

**Variable d'environnement** : `VITE_API_URL` (voir `.env.example`).
