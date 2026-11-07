---
created: 2026-11-07T00:20:00Z
updated: 2026-11-07T00:32:50Z
---

# Clôture de l'Epic 004 — epic-004-pilotage-et-delais

**Workstreams :** WS-05 Pilotage (principal), WS-03 Traitement et cycle de vie, WS-04 Notifications
**Statut :** 🟡 **Préparé, pas encore clos** — en attente des relectures (étape 1 de la procédure de clôture)
**Objectif :** le service se pilote et les délais se tiennent.

Registre figé de ce que cet Epic a livré. Le détail, story par story, vit dans `EPIC_EXECUTION.md` et chaque `US-NNN.md`. Le comportement et l'implémentation de WS-05 sont dans `ws-func-05` / `ws-tech-05` (nouveaux) ; les apports à WS-03 et WS-04 ont été intégrés à leurs paires existantes, qui couvraient déjà ces Workstreams en entier. Le précédent est `epic-003-demandes-et-traitement/epic-003-closeout.md`.

## User stories livrées

| User story | Titre | Spec | PR |
|---|---|---|---|
| US-016 | Gérer les types de documents | [US-016.md](US-016.md) | #50 |
| US-017 | Expiration automatique | [US-017.md](US-017.md) | #51 |
| US-018 | Filtres et recherche | [US-018.md](US-018.md) | #52 |
| US-019 | Document final : dépôt et téléchargement | [US-019.md](US-019.md) | #53 |
| US-020 | Tableau de bord | [US-020.md](US-020.md) | #55 |
| US-021 | E-mails enrichis | [US-021.md](US-021.md) | #56 |

Les six stories sont **fusionnées et en production** (2026-11-07 ; routes `/admin/document-types`, `/dashboard`, `/requests/{id}/final-document`, `/internal/expire` vérifiées en ligne ; pages `/types-de-documents` et `/tableau-de-bord` servies). **Aucune n'est encore « Terminé »** : la relecture par un autre membre manque. US-016, US-017, US-018 et US-021 sont les **versions du capitaine** ; aucun porteur n'avait livré la sienne à la fusion.

## Reste à faire avant la clôture (hors relectures)

- **`CRON_TOKEN`** (US-017) : la même valeur aléatoire, à poser par le capitaine dans Render et dans les secrets GitHub Actions. Sans elle, l'expiration à la lecture fonctionne, mais la tâche quotidienne échoue (503) et une demande que personne n'ouvre n'expire pas (ni son e-mail).
- **`BREVO_API_KEY`** : toujours absente ; aucun e-mail de cet Epic ne part en production (même point que les epics 002 et 003).
- **Essai de bout en bout dans le navigateur, en production**, avec les comptes du personnel : types, filtres, document final, tableau de bord.

## Écarts par rapport à l'affinage et aux stories

- **US-021 — lien de téléchargement** : il ne peut pas figurer dans l'e-mail « Prête », envoyé avant que l'agent puisse déposer le document final (il ne le peut qu'à Prête). Il part dans un e-mail à part, « document final disponible », au moment du dépôt.
- **US-018 et US-017** filtrent et comparent les dates en Python, côté serveur, plutôt qu'en SQL : SQLite (tests) et PostgreSQL ne comparent pas pareil les dates avec fuseau ni les textes sans accents. Tenable au volume du service ; à revoir s'il grossit beaucoup.
- **US-020 — « bloquée »** se mesure depuis la soumission (échéance = soumission + délai), pas depuis l'entrée en Reçue.

## Contributions aux autres Workstreams

Intégrées à leurs specs (elles couvrent déjà tout le Workstream) :
- **WS-03** (US-017, US-019) : statut Expirée et tâche quotidienne ; document final → `ws-func-03` §4–5, `ws-tech-03` §7–8.
- **WS-04** (US-021) : liens, e-mail Expirée enrichi, e-mail « document final disponible » → `ws-func-04` §1, `ws-tech-04` §1, §3.
- **WS-00** : nouveau workflow `.github/workflows/expire.yml` ; variable `CRON_TOKEN` dans `render.yaml` ; `README.md` § Déploiement.
- **WS-01** : le responsable arrive sur le tableau de bord après connexion, et la connexion revient à la page demandée (`?suite=`, chemins de ce site seulement).

## Règles sorties d'`epic-004-refinement.md`

| Règle | Document propriétaire |
|---|---|
| Q1 — tâche quotidienne : route interne à jeton partagé, appelée par GitHub Actions | `ws-tech-03` §7 (mise en œuvre de l'ADR-007) ; `README.md` § Déploiement |
| Q2 — définition de « bloquée » et « à prendre en charge » | `ws-func-05` §3 |
| Q3 — tableau de bord pour l'agent et le responsable | `ws-func-05` §3 |
| Q4 — un délai changé ne touche pas les demandes déjà soumises ; pas de suppression de type | `ws-func-05` §1 |
| Q5 — le téléchargement ne vaut pas Remise | `ws-func-03` §5 ; `PLAN.md` (corrigé à l'ouverture) ; **`PRD.md` capacité 16 à clarifier** (voir ci-dessous) |
| Q6 — filtres côté serveur | `ws-func-05` §2, `ws-tech-05` §2 |
| Q7 — répartition avec versions du capitaine | `PROJECT_WORKFLOW.md` n'en dit rien : la règle reste propre aux epics 003 et 004 et est consignée dans leurs affinages et closeouts |

## Contrôle de PRD.md et SOLUTION_DESIGN.md (étape 5)

- **`PRD.md` capacité 16** : « Dépôt (à Prête) → téléchargement par l'étudiant → Remise » peut se lire comme si le téléchargement valait Remise, ce que Q5 a écarté. Proposition : « Dépôt (à Prête) → téléchargement par l'étudiant ; l'agent enregistre la Remise (capacité 10) ». **À confirmer par le capitaine avant modification.**
- **`SOLUTION_DESIGN.md` ADR-007** : décrit bien ce qui est construit ; rien d'obsolète. §4 (composants) ne mentionne pas la route interne : facultatif.

## Suivi

*À compléter à la clôture effective :* Milestone `epic-004-pilotage-et-delais` (n° 4) — issues #43 à #48, ouvertes jusqu'à la validation de chaque story ; puis fermeture du Milestone (étapes 2 et 7).
