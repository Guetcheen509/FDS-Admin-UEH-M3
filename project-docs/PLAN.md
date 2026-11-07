---
created: 2026-09-08T17:38:40Z
updated: 2026-11-07T01:30:38Z
---

# PLAN.md — FDS_ADMIN-UEH

**Répond à :** dans quel ordre, regroupé en quels Epics ?
**Dépend de :** `SOLUTION_DESIGN.md` pour les identifiants de Workstream.

> **Statut : V1 (2026-11-05).** Cinq Epics, dans l'ordre Must → Should → Could. Le statut au jour le jour vit dans `project-docs/execution/EPIC_EXECUTION.md`, pas ici.

> **Rappel de vocabulaire (générique — voir aussi `GLOSSARY.md` § Workstream, Epic et Milestone) :**
> - **Epic** = *quand, et quelle quantité à la fois*. Étape de construction séquentielle et bornée dans le temps, regroupant un ou plusieurs Workstreams (définis dans `SOLUTION_DESIGN.md`). Identifiant `epic-NNN-name` (dossier à trois chiffres).
> - **User story** = l'unité concrète de travail à l'intérieur d'un Epic. Identifiant `US-NNN`, séquentiel sur tout le projet, jamais remis à zéro par Epic.
> - **Milestone** = ce qui est livré — la représentation GitHub d'un Epic, dès lors qu'un outil de suivi est utilisé.

---

## Vue d'ensemble des Epics

> 1. Dans quel ordre les domaines fonctionnels seront-ils réellement travaillés, et pourquoi cet ordre ?
> 2. Un Epic est-il bloqué par l'achèvement d'un autre ?
> 3. Deux Epics pourraient-ils véritablement avancer en parallèle, ou le séquentiel est-il réellement nécessaire ici — et pourquoi ?

| Ordre | Epic | Ce qu'il livre | Workstreams | Priorité | Bloqué par | Statut |
|---|---|---|---|---|---|---|
| 1 | `epic-001-socle-et-squelette` | Dépôt structuré, contrôles d'architecture, CI, **premier déploiement** et squelette ambulant de bout en bout | WS-00, tranche de WS-02 et WS-03 | Must | — | 🟡 Livré et en production — clôture en attente des relectures (`epic-001-closeout.md`) |
| 2 | `epic-002-comptes-et-acces` | Vrais comptes et vrais rôles | WS-01 | Must | epic-001 | 🟡 Livré et en production — clôture en attente des relectures (`epic-002-closeout.md`) |
| 3 | `epic-003-demandes-et-traitement` | Le cœur métier complet : déposer, traiter, rejeter, remettre, être notifié | WS-02, WS-03, WS-04 | Must | epic-002 | 🟡 Livré le 2026-11-06 — clôture en attente des relectures |
| 4 | `epic-004-pilotage-et-delais` | Le pilotage du service et les délais | WS-05, WS-03, WS-04 | Should | epic-003 | 🟡 Livré le 2026-11-07 — clôture en attente des relectures |
| 5 | `epic-005-complements` | Les compléments | WS-05, WS-06, WS-03 | Could | epic-003 | 🟡 Livré le 2026-11-07 — clôture en attente des relectures |

**Pourquoi cet ordre.** Must, puis Should, puis Could : c'est le contrat de périmètre du cours. L'epic-001 vient en premier parce qu'il **déploie tôt** — une application presque vide mais en ligne retire le plus gros risque du projet (NFR § Risques) — et qu'il prouve que la chaîne navigateur → API → base fonctionne avant d'y mettre les règles métier. L'epic-002 précède l'epic-003 parce qu'une demande appartient à un étudiant identifié.

**Séquentiel : un Epic à la fois.** Un Epic n'est ouvert qu'une fois le précédent fermé. À l'intérieur d'un Epic, les membres de l'équipe prennent des stories différentes en parallèle dès qu'elles ne touchent pas les mêmes fichiers (par exemple, dans l'epic-004, le tableau de bord et les e-mails enrichis).

**Exception décidée par l'équipe (2026-11-06) : l'epic-002 est ouvert avant la fermeture de l'epic-001.** L'epic-001 est entièrement livré et en production ; il n'attend plus que la relecture de ses cinq stories par les coéquipiers, invités le 2026-11-06. Avec le dépôt définitif le 6 novembre à 23 h 59, attendre ces relectures coûtait du temps de construction. L'exception est bornée : **un seul Epic est en construction à la fois** (l'epic-002) ; l'epic-001 ne reçoit plus de code, seulement sa clôture.

## Tâches à accomplir — référence

*Renvoi vers `PRD.md` § Tâches à accomplir, et non une seconde copie.*

> 1. Chaque tâche à accomplir correspond-elle à exactement un Epic, ou l'une d'elles s'étend-elle sur plusieurs ?

Les Jobs to Be Done sont dans `PRD.md` §4. Le job de l'**étudiant** (soumettre et suivre sans se déplacer) s'étend sur trois Epics : il est rendu possible par l'epic-001, sûr par l'epic-002, complet par l'epic-003. Celui de l'**agent** est livré par l'epic-003 ; celui du **responsable**, par l'epic-004.

## Priorisation MoSCoW

> 1. Pour chaque tâche à accomplir, qu'est-ce qui est vraiment *Must-have* (indispensable), par opposition à *Should* (souhaitable), *Could* (possible) ou *Won't* (exclu) pour la V1 ?
> 2. Quel est le coût de s'être trompé sur quelque chose marqué indispensable et qui se révèle inutile ?
> 3. Y a-t-il quelque chose marqué exclu dont on risque quand même de vous parler — et qui vaut d'être énoncé explicitement plutôt qu'abandonné en silence ?

**La priorité de chaque capacité est dans `PRD.md` §6** (colonne « Priorité »), et le Won't Have dans `PRD.md` §13. Ce plan ne les recopie pas : il les répartit en Epics (ci-dessus).

**Coût d'une erreur sur un Must** : faible, car le Must suit le périmètre imposé par le cours — c'est le Should et le Could qui risquent de ne pas tenir dans le délai. Tout élément non livré sera justifié dans le §2 du rapport (« prévu vs réalisé »).

**L'exclusion dont on parlera quand même** : le téléchargement du document final. Le cahier des charges le classait en Won't Have ; il est en Should Have pour suivre le périmètre du cours (`PRD.md` §6). Il est livré par l'epic-004.

## Détail par Epic

*Une section par Epic, une fois les Epics ci-dessus identifiés.*

> **Questions à se poser, pour chaque Epic :**
> 1. Que livre cet Epic que le précédent ne livrait pas ?
> 2. Quel ou quels Workstreams touche-t-il principalement ?
> 3. Quel est l'objectif en une phrase qu'une partie prenante pourrait répéter correctement ?

### epic-001-socle-et-squelette — Must
**Objectif** : une application presque vide mais **déployée**, où une demande traverse tout le système.
- Structure du dépôt, scaffolds `backend/` (quatre couches) et `frontend/` (FSD), contrôles `test_architecture.py` et Steiger qui passent.
- CI GitHub Actions sur chaque Pull Request.
- Déploiement : frontend sur Vercel, API sur Render, base sur Neon.
- Squelette ambulant (cahier des charges §5) : un étudiant simulé soumet une demande, un agent simulé la fait avancer, l'étudiant voit le nouveau statut — sans authentification réelle.

### epic-002-comptes-et-acces — Must
**Objectif** : chacun se connecte avec son vrai compte et ne voit que ce que son rôle permet.
- Inscription de l'étudiant avec matricule ; connexion par JWT de 8 heures ; mot de passe oublié.
- Blocage de 15 minutes après 5 échecs.
- Rôles vérifiés sur toutes les routes ; un étudiant ne voit que ses demandes ; le responsable ne modifie aucune demande.
- Comptes d'agent et de responsable créés par l'administrateur du système (script).

### epic-003-demandes-et-traitement — Must
**Objectif** : une demande réelle va de la soumission à la remise, avec tous ses cas d'erreur.
- Soumission complète : type, pièces, carte d'étudiant obligatoire, année obligatoire pour un relevé, numéro de ticket ; fichiers dans Supabase Storage.
- Modification et annulation tant que la demande est Soumise.
- Machine à états complète, rejet avec motif obligatoire, enregistrement de la remise, historique en ajout seul.
- E-mails de base à chaque changement de statut.

### epic-004-pilotage-et-delais — Should
**Objectif** : le service se pilote et les délais se tiennent.
- Tableau de bord (agent et responsable), filtres et recherche.
- Gestion des types de documents et de leur délai par le responsable.
- Expiration automatique (à la lecture + tâche quotidienne GitHub Actions).
- Dépôt du document final par l'agent, téléchargement par l'étudiant ; l'agent enregistre toujours la Remise lui-même (`PRD.md` capacité 10 ; epic-004-refinement Q5).
- E-mails enrichis.

### epic-005-complements — Could
**Objectif** : mesurer la satisfaction et enrichir le suivi.
- Statistiques et rapports filtrés par période et par type de document.
- Messages entre l'étudiant et l'agent sur une demande.
- Évaluation de satisfaction après la remise (mesure de l'hypothèse, `PRD.md` §11).
- Archivage automatique après 6 mois.

## Prochaines étapes immédiates

> 1. Quelle est la toute prochaine action concrète — et non une reformulation de la feuille de route entière ?
> 2. Cette section risque-t-elle de devenir vite obsolète — le statut au quotidien devrait-il plutôt vivre dans un suivi dédié (`project-docs/execution/EPIC_EXECUTION.md`) ?

Les documents fondateurs sont terminés (PRD, NFR, SOLUTION_DESIGN, PLAN, GLOSSARY, PROJECT_WORKFLOW, AGENTS.md) et le suivi GitHub est en place (Milestones, tableau n° 3).

**L'epic-001 est livré** ; sa clôture attend les relectures (`project-docs/execution/epic-001-socle-et-squelette/epic-001-closeout.md`).

**L'epic-002 est livré (2026-11-06)** ; sa clôture attend aussi les relectures (`project-docs/execution/epic-002-comptes-et-acces/epic-002-closeout.md`).

**L'epic-003 est livré (2026-11-06)** ; sa clôture attend aussi les relectures (`project-docs/execution/epic-003-demandes-et-traitement/epic-003-closeout.md`).

**L'epic-004 est livré (2026-11-07)** ; sa clôture attend aussi les relectures (`project-docs/execution/epic-004-pilotage-et-delais/epic-004-closeout.md`).

**L'epic-005 est livré (2026-11-07)** : avec lui, **tout le périmètre Must + Should + Could est en production**. Sa clôture attend les relectures (`project-docs/execution/epic-005-complements/epic-005-closeout.md`).

**Prochaine action** : le capitaine crée les comptes réels de l'agent et du responsable (`README.md` § Administrateur du système) et pose `BREVO_API_KEY` et `CRON_TOKEN` ; l'équipe relit les stories des cinq epics ; puis le rapport final (« prévu vs réalisé », revues, learnings) et la fermeture des epics.

Au-delà de ce point, le statut courant vit dans `project-docs/execution/EPIC_EXECUTION.md` : cette section ne nomme que la prochaine action.

---

*PLAN.md — FDS_ADMIN-UEH — V1.*
