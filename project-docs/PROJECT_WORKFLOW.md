---
created: 2026-09-08T17:38:40Z
updated: 2026-12-05T16:22:39Z
---

# PROJECT_WORKFLOW.md — FDS_ADMIN-UEH

**Répond à :** comment le travail circule-t-il réellement, et quel document dois-je toucher et quand ?
**Dépend de :** tout ce qui précède — c'est le tissu conjonctif.

> **Statut : V1 (2026-11-05).** Le travail est suivi sur GitHub.

---

## Quel document mettre à jour, et quand

*Générique — réutilisez ce tableau tel quel, en n'ajustant les noms de documents que s'ils changent.*

| Document | Granularité | Mis à jour quand |
|---|---|---|
| `project-docs/execution/EPIC_EXECUTION.md` | Par user story | En continu — chaque fois que le statut d'une user story change |
| `project-docs/functional-specs/`, `project-docs/technical-specs/` | Par Workstream | De façon incrémentale, à mesure qu'une user story est livrée |
| `project-docs/reviews/` | **Par constat** | **À l'instant où une croyance se révèle fausse** — et non à la fin du travail. Voir le README de ce dossier ; c'est la ligne la plus souvent ignorée, et la seule dont le coût augmente avec l'attente |
| `project-docs/PLAN.md` | Par Epic | Seulement quand un Epic entier commence ou s'achève |
| `project-docs/PRD.md` | Par décision | Seulement quand une véritable décision de produit ou de périmètre change |
| `project-docs/SOLUTION_DESIGN.md` (§ ADR) | Par décision d'architecture | Quand un véritable choix d'architecture est fait ou change |
| `project-docs/NFR.md` | Par exigence | Quand une exigence de qualité, un risque ou une dépendance apparaît ou change |
| `project-docs/GLOSSARY.md` | Par terme | Avant qu'un terme nouveau ou ambigu ne soit employé ailleurs |
| `project-docs/learnings/` | Par pratique réutilisable | Quand une revue se révèle vraie au-delà de cette base de code. Écrit après coup, délibérément — contrairement à une revue |
| `project-docs/PROJECT_WORKFLOW.md` | Par convention | Quand une convention de processus change |
| `CLAUDE.md` / `AGENTS.md` | Faits critiques pour une session | Quand change un fait que chaque session doit connaître |
| `project-docs/execution/epic-NNN-*/epic-NNN-refinement.md` | Par Epic | Écrit à l'affinage, avant qu'aucune user story n'existe, mis à jour tant que l'Epic est ouvert. **Le seul endroit où une règle en cours de travail peut vivre** — vidé dans les documents ci-dessus à la clôture de l'Epic |
| `project-docs/exploration/` | Jamais mis à jour | Écrit une fois, gardé tel qu'il est arrivé, jamais rangé et jamais cité comme une décision |

> **Questions à se poser :**
> 1. Pour chaque document, quel événement du monde réel devrait déclencher sa mise à jour ?
> 2. Un document est-il mis à jour selon un calendrier au lieu de l'être quand le fait qu'il porte change réellement — signe qu'il n'est peut-être pas le bon propriétaire de ce fait ?
> 3. Quelle ligne, ici, ne s'est jamais déclenchée une seule fois ? Un `reviews/` intact après du travail réel ne veut pas dire que rien n'a été appris ; cela veut dire que les constats sont partis dans une conversation qui n'existe plus.
> 4. Prenez la dernière règle que vous avez appliquée. Quelle ligne ci-dessus en est propriétaire, et y est-elle réellement écrite — ou n'existe-t-elle que dans une revue, un message de commit, ou la tête d'un agent ? Une règle que l'équipe ne peut pas consulter est une règle qu'un seul d'entre vous suit.

---

## Suivi du travail (outil de suivi)

*À généraliser selon l'outil réellement employé — GitHub Issues/Projects, ou quelque chose de plus simple.*

> **Questions à se poser :**
> 1. Quel outil suivra réellement le travail — un tableau, un tableur, de simples issues ?
> 2. Par quels états le travail passe-t-il, et qui l'y fait passer ?
> 3. Des champs personnalisés sont-ils réellement nécessaires, ou la ligne `Status` du format de user story suffit-elle déjà ?

**Le travail est suivi sur GitHub**, dépôt `Guetcheen509/FDS-Admin-UEH-M3` :

| Élément du projet | Sur GitHub |
|---|---|
| User story `US-NNN` | Une **Issue** |
| Epic `epic-NNN-*` | Un **Milestone** (même titre que l'Epic) |
| Avancement | Un tableau **Projects (Kanban)** nommé **« FDS_ADMIN-UEH »** |

**Les états d'une user story, et qui l'y fait passer :**
| Colonne | Quand | Qui |
|---|---|---|
| **À faire** | La story est créée (compétence `user-story`) | Celui qui la crée |
| **En cours** | Une branche est créée pour elle | Le membre qui la prend |
| **En revue** | Sa Pull Request est ouverte | Le même membre |
| **Terminé** | La story a été relue par un autre membre et validée par le capitaine ; l'Issue est fermée | Le capitaine |

**Pas de champ personnalisé** : la colonne du tableau, le Milestone et la ligne `**Statut :**` du fichier de la story suffisent.

**Branches** : une branche par user story, nommée `us-NNN-<slug>` ; jamais de commit direct sur `main` une fois l'epic-001 commencé.

**Relecteurs** (décidé le 2026-11-06, `epic-001-refinement.md` Q7) : `wiycleph00` (JOSPEPH Wiycleph) et `EdiasP` (PIERRE Rose Sona Ediasqua), invités sur le dépôt avec le droit d'écriture. Chaque Pull Request est relue par un membre qui n'en est pas l'auteur ; une relecture après fusion (commentaire sur la PR) compte pour les stories de l'epic-001, fusionnées avant l'arrivée des relecteurs.

**Lier une Pull Request à son Issue** : écrire `Refs #N` dans la description, **pas** « Ferme #N » (GitHub ne reconnaît que les mots-clés anglais) ni `Closes #N` (l'Issue se fermerait à la fusion, avant la relecture) — `reviews/01` F5.

**`main` est protégée sur GitHub** (US-002, 2026-11-05) : toute modification, documentation comprise, arrive par une Pull Request dont les contrôles `backend` et `frontend` sont verts ; aucun push direct ni forcé, administrateurs compris. La relecture par un autre membre sera aussi exigée par GitHub dès que les coéquipiers seront collaborateurs du dépôt.

**Dépôt public et runner de la VM** (décidé le 2026-12-05, US-028) : le dépôt est public, alors qu'un runner auto-hébergé tourne sur la VM de la Fac (ADR-015). Dans une Pull Request venue d'un **fork**, c'est le workflow **de l'auteur** qui s'exécute : il pourrait viser le runner `proxmox` et lancer son propre code sur la VM. D'où trois règles :
- GitHub exige une **approbation manuelle avant tout workflow d'un contributeur extérieur** (Settings → Actions → General → *Require approval for all external contributors*).
- **Ne jamais approuver** l'exécution d'une PR de fork qui modifie `.github/`, `deploy/` ou un `Dockerfile` ; dans le doute, ne pas approuver : la PR peut être relue sans lancer la CI.
- `cd-vm.yml` ne se déclenche qu'après un **push** sur `main` de ce dépôt, jamais pour une PR (même depuis une branche de fork nommée `main`).

> **Cette section est celle que les compétences `epic` et `user-story` consultent.** Ces deux-là sont écrites GitHub d'abord ; `CLAUDE.md` porte la décision et dit comment appliquer celle des deux voies que vous retenez. Répondez ici, puis élaguez `CLAUDE.md` en conséquence.

---

## Format de user story

Voir `project-docs/templates/user-story.md` — copie du même format, ne le dupliquez pas ici.

---

## Définition du « terminé » (au niveau du projet)

> 1. Quel est le seuil universel que chaque user story doit franchir avant d'être terminée, indépendamment de sa propre définition du « terminé » ?

Une user story n'est **terminée** que si **tout** ce qui suit est vrai :

1. Ses critères d'acceptation passent — **y compris les cas d'erreur** (refus, rejet, transition interdite).
2. Ses tests sont écrits et passent ; **aucune fonction n'a un score CRAP de 30 ou plus** (`NFR.md` § Maintenabilité).
3. La CI est verte : `pytest` (dont `tests/unit/test_architecture.py`), `npx steiger src`, `npm test`.
4. Sa Pull Request a été **relue par un autre membre de l'équipe** avant la fusion.
5. Chaque message de commit cite **`US-NNN`**.
6. Sa section **« As-built notes »** dit ce qui a réellement été construit, y compris ce qui s'écarte du plan.
7. `project-docs/execution/EPIC_EXECUTION.md` est à jour, et la fonctionnalité est **déployée en production**.

Un constat faux découvert pendant la story est consigné **sur le moment** dans `project-docs/reviews/`, pas à la fin.

---

## Référence de vocabulaire

Chaque terme employé dans les spécifications, dans ce document et dans les conversations doit se résoudre dans `GLOSSARY.md`.

> **Question :** chaque terme employé dans les spécifications est-il traçable jusqu'à une entrée du glossaire ?

---

## Étapes d'amorçage de l'outil de suivi

*À généraliser une fois l'outil ci-dessus choisi.*

> **Question :** quelles sont les étapes de réglage, à faire une seule fois et dans l'ordre, dont a besoin quelqu'un qui démarre de zéro avant que la première user story puisse être créée ?

**Une étape est fixe, quel que soit l'outil de suivi retenu :**

```bash
git config core.hooksPath .githooks
```

Une commande, une fois par clone. Elle active `.githooks/pre-commit`, qui estampille `updated:` en UTC sur chaque fichier markdown indexé. Sautez-la et les dates cessent de bouger en silence, ce qui est pire que de ne pas en avoir — une date présente et fausse se lit comme vraie.

**Puis, une seule fois pour le projet, dans cet ordre :**

1. Installer GitHub CLI (`gh`) et s'y connecter : `gh auth login` — chaque membre le fait lui-même, avec son propre compte.
2. Créer le tableau Projects **« FDS_ADMIN-UEH »**, avec les colonnes À faire / En cours / En revue / Terminé, et le lier au dépôt.
3. Créer les cinq Milestones, un par Epic de `PLAN.md`, avec exactement le nom du dossier de l'Epic (`epic-001-socle-et-squelette`, …).
4. Dans `.claude/skills/epic/SKILL.md` et `.claude/skills/user-story/SKILL.md`, remplacer `[OWNER]/[REPO]` par `Guetcheen509/FDS-Admin-UEH-M3`, et `[TRACKER_PROJECT_NUMBER]` / `[Tracker Project Name]` par le numéro et le nom du tableau.

**Pour chaque nouveau membre** : cloner le dépôt, `git config core.hooksPath .githooks`, puis l'étape 1.

---

*PROJECT_WORKFLOW.md — FDS_ADMIN-UEH — V1.*
