---
created: 2026-11-07T01:30:00Z
updated: 2026-11-07T01:30:38Z
---

# Clôture de l'Epic 005 — epic-005-complements

**Workstreams :** WS-06 Échanges et satisfaction (principal), WS-05 Pilotage, WS-03 Traitement et cycle de vie
**Statut :** 🟡 **Préparé, pas encore clos** — en attente des relectures (étape 1 de la procédure de clôture)
**Objectif :** mesurer la satisfaction et enrichir le suivi.

Registre figé de ce que cet Epic a livré. Le détail, story par story, vit dans `EPIC_EXECUTION.md` et chaque `US-NNN.md`. WS-06 a sa nouvelle paire `ws-func-06` / `ws-tech-06` ; les apports à WS-03 (archivage) et WS-05 (statistiques) sont intégrés à leurs paires existantes. Le précédent est `epic-004-pilotage-et-delais/epic-004-closeout.md`.

**Avec cet Epic, tout le périmètre Must + Should + Could du `PRD.md` §6 est en production** (capacités 1 à 21).

## User stories livrées

| User story | Titre | Spec | PR |
|---|---|---|---|
| US-022 | Archivage automatique | [US-022.md](US-022.md) | #63 |
| US-023 | Messages sur une demande | [US-023.md](US-023.md) | #64 |
| US-024 | Évaluation de satisfaction | [US-024.md](US-024.md) | #65 |
| US-025 | Statistiques et rapports | [US-025.md](US-025.md) | #66 |

Les quatre stories sont **fusionnées et en production** (2026-11-07 ; routes `/statistics`, `/requests/{id}/messages`, `/requests/{id}/rating`, `/my-requests?archived=true` vérifiées en ligne ; migrations `0007` et `0008` passées ; page `/statistiques` servie). **Aucune n'est encore « Terminé »** : la relecture par un autre membre manque. US-022, US-023 et US-024 sont les **versions du capitaine** ; aucun porteur n'avait livré la sienne.

**Construction en pile.** Chaque branche est partie de la précédente (US-023 de US-022, etc.) : les messages et l'évaluation refusent une archive, et les statistiques lisent les évaluations. Les PR ont été fusionnées dans l'ordre, sans conflit.

## Reste à faire avant la clôture (hors relectures)

- **`BREVO_API_KEY`** : sans elle, l'e-mail « nouveau message » (US-023) ne part pas, comme tous les autres.
- **Comptes réels de l'agent et du responsable**, créés par le capitaine avec `tools/manage_staff.py` (`README.md` § Administrateur du système) : sans eux, personne ne peut essayer en production les écrans du personnel.
- **Essai de bout en bout dans le navigateur, en production**.

## Écarts par rapport à l'affinage et aux stories

- **US-024** : l'évaluation est servie par sa propre route (`GET /requests/{id}/rating`), pas dans le détail de la demande ; même comportement, décidé par la BLL.
- **US-025** : un test attendait l'heure d'été d'Haïti ; depuis le 1er novembre c'est UTC−5. Le code avait raison.
- **Aucune règle n'a été contredite** par la lecture du code ; l'affinage a corrigé le `GLOSSARY.md` (l'archivage ne passe pas par la tâche quotidienne).

## Contributions aux autres Workstreams

- **WS-03** (US-022) : archivage calculé → `ws-func-03` §6, `ws-tech-03` §9.
- **WS-05** (US-025) : statistiques et rapport CSV → `ws-func-05` §4, `ws-tech-05` §4.
- **WS-04** (US-023) : e-mail « nouveau message » → `ws-func-04` §1 (renvoi vers `ws-func-06`).

## Règles sorties d'`epic-005-refinement.md`

| Règle | Document propriétaire |
|---|---|
| Q1 — archivage calculé à la lecture (183 jours après la dernière ligne d'historique), lecture seule | `ws-func-03` §6 ; `GLOSSARY.md` § Tâche quotidienne (corrigé à l'ouverture) |
| Q2 — messages : étudiant et agent écrivent, responsable lit, 1 000 caractères, pas sur une archive, e-mail sans le texte | `ws-func-06` §1 |
| Q3 — note de 1 à 5, une fois, après la Remise ; satisfait = 4 ou 5 | `ws-func-06` §2 |
| Q4 — statistiques du responsable, période et type, CSV sans données personnelles | `ws-func-05` §4 |
| Q5 — répartition avec versions du capitaine | propre aux epics 003 à 005, consignée dans leurs affinages et closeouts |

## Contrôle de PRD.md et SOLUTION_DESIGN.md (étape 5)

- **`PRD.md`** : capacités 18 à 21 conformes à ce qui est construit ; §11 (indicateur de satisfaction) désormais mesurable dans l'application. Rien d'obsolète.
- **`SOLUTION_DESIGN.md`** : §8 et §13 (pas de temps réel, rafraîchissement toutes les 30 s) décrivent bien les messages ; le schéma §6 ne liste pas les tables `messages` et `ratings` — **à ajouter** au §6 au rapport final (modification de document d'architecture, à confirmer par le capitaine).

## Suivi

*À compléter à la clôture effective :* Milestone `epic-005-complements` (n° 5) — issues #58 à #61, ouvertes jusqu'à la validation de chaque story ; puis fermeture du Milestone (étapes 2 et 7).
