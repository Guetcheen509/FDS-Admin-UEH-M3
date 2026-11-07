---
created: 2026-11-07T00:30:00Z
updated: 2026-11-07T01:30:38Z
---

# Affinage de l'Epic 005 — epic-005-complements

**Workstreams :** WS-06 Échanges et satisfaction (principal), WS-05 Pilotage, WS-03 Traitement et cycle de vie
**Statut :** 🟡 Livré le 2026-11-07 — **les règles de ce fichier ont déménagé** dans leurs documents propriétaires (tableau de `epic-005-closeout.md`) ; il reste comme l'histoire de l'Epic.
**Objectif** (`PLAN.md`) : mesurer la satisfaction et enrichir le suivi.

Tant que l'Epic est ouvert, ce fichier porte ses règles et ses questions ouvertes (`AGENTS.md` §7). Ouvert avant la fermeture des epics 001 à 004, qui n'attendent que leurs relectures (même exception).

---

## 1. Périmètre — capacités Could du PRD §6

| # | Capacité | Où en est-on |
|---|---|---|
| 18 | **Statistiques et rapports** filtrés par période et par type : nombre, répartition par statut, délai moyen, demandes en retard (responsable) | Le tableau de bord (US-020) donne ces chiffres sur toute la période, sans filtre ; les filtres de dates et de type existent pour la file (US-018) |
| 19 | **Messages** entre l'étudiant et l'agent sur une demande | Rien |
| 20 | **Évaluation de satisfaction** après la Remise : note et commentaire — mesure l'indicateur « ≥ 80 % d'étudiants satisfaits » (`PRD.md` §11) | Rien |
| 21 | **Archivage** : une demande clôturée depuis plus de 6 mois sort des listes courantes et reste consultable dans « Archives » | Rien |

Avec ce lot, **tout le périmètre Must + Should + Could** du PRD §6 est livré.

## 2. Constats (lecture du code et des documents au 2026-11-07)

| # | Constat | Statut |
|---|---|---|
| E5-1 | `status_history` donne la date de clôture d'une demande (dernière ligne, vers un statut final) : l'archivage peut se **calculer** sans colonne ni tâche. Le `GLOSSARY.md` dit pourtant que la tâche quotidienne déclenche l'archivage → Q1. | Constaté |
| E5-2 | `SOLUTION_DESIGN.md` §8 et §13 : **pas de temps réel** ; les messages se rafraîchissent toutes les 30 s (`REFRESH_INTERVAL_MS`). Aucune nouvelle dépendance. | Constaté |
| E5-3 | Deux tables nouvelles (`messages`, `ratings`) : migration `0007`. | Constaté |
| E5-4 | `bll_search` (US-018) et `bll_dashboard` (US-020) se réutilisent pour les statistiques par période et par type. | Constaté |
| E5-5 | **Clé Brevo toujours absente en production** : un éventuel e-mail de nouveau message ne partira qu'après. | Constaté — reporté par le capitaine |

## 3. Questions ouvertes, avec recommandation

| # | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Archivage : colonne mise à jour par la tâche quotidienne, ou calcul ? | **Calcul** : une demande est archivée si elle est à un statut final et que sa dernière ligne d'historique a **plus de 6 mois** (183 jours). Rien à stocker, rien qui puisse se désynchroniser, aucune tâche de plus. Corriger la phrase du `GLOSSARY.md` (« la tâche quotidienne déclenche l'expiration », sans l'archivage). Onglet « Archives » dans la file et dans « Mes demandes », mêmes droits ; une archive ne s'écrit plus (ni message, ni évaluation). | **Décidé (2026-11-07)** — recommandation retenue |
| Q2 | Messages : qui, quand, et prévient-on par e-mail ? | L'**étudiant propriétaire** et l'**agent** écrivent ; le **responsable lit** ; 1 000 caractères au plus, texte seul, pas de pièce jointe. On écrit tant que la demande **n'est pas archivée** (un statut final reste ouvert aux échanges, par exemple après un rejet). **E-mail à l'étudiant** quand l'agent écrit (sans le contenu du message, seulement le lien) ; pas d'e-mail au personnel, qui voit un compteur dans la file. | **Décidé (2026-11-07)** — recommandation retenue |
| Q3 | Satisfaction : quelle échelle, quand, combien de fois ? | **Note de 1 à 5** et commentaire facultatif (500 caractères), **une seule fois**, seulement sur une demande **Remise** et par son étudiant. « Satisfait » = **4 ou 5**. Le taux de satisfaits est l'indicateur du PRD §11. | **Décidé (2026-11-07)** — recommandation retenue |
| Q4 | Statistiques : pour qui, et quel « rapport » ? | **Responsable seulement** (PRD §6) : page « Statistiques » avec période (du / au, jours d'Haïti) et type ; nombre, répartition par statut, délai moyen jusqu'à Prête, demandes en retard, **taux de satisfaction** ; le rapport est un **export CSV** de ces chiffres et de la liste des demandes de la période (sans données personnelles au-delà du ticket et du type). | **Décidé (2026-11-07)** — recommandation retenue |
| Q5 | Répartition | Même règle que les epics 003 et 004 : stories confiées aux coéquipiers, **versions du capitaine construites en parallèle**. | **Décidé (2026-11-07)** — recommandation retenue |

## 4. Lot de user stories, dans l'ordre de construction

| User story | Titre | Périmètre en une ligne | Workstream | Dépend de |
|---|---|---|---|---|
| **US-022** | Archivage automatique | Archivée = finale depuis plus de 6 mois (calculé) ; hors des listes courantes ; onglet « Archives » ; lecture seule | WS-03 | — |
| **US-023** | Messages sur une demande | Table `messages` ; fil sur le détail (étudiant, agent ; responsable en lecture) ; e-mail à l'étudiant quand l'agent écrit | WS-06 | — |
| **US-024** | Évaluation de satisfaction | Table `ratings` ; note 1–5 et commentaire, une fois, après la Remise | WS-06 | — |
| **US-025** | Statistiques et rapports | Page « Statistiques » du responsable, période et type, taux de satisfaction, export CSV | WS-05 | US-024 |

**Ordre** : US-022, US-023 et US-024 en parallèle (US-023 et US-024 partagent la migration `0007` : la seconde fusionnée passera en `0008`) → US-025.

## 5. Répartition (Q5)

| User story | Porteur |
|---|---|
| US-022 Archivage automatique | EdiasP |
| US-024 Évaluation de satisfaction | EdiasP |
| US-023 Messages sur une demande | wiycleph00 |
| US-025 Statistiques et rapports | Guetcheen509 |

Comme pour les epics 003 et 004, le capitaine construit une version de chaque story en parallèle ; la meilleure est retenue.
