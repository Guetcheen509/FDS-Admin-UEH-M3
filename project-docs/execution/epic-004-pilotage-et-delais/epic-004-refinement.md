---
created: 2026-11-06T23:00:00Z
updated: 2026-11-07T00:32:50Z
---

# Affinage de l'Epic 004 — epic-004-pilotage-et-delais

**Workstreams :** WS-05 Pilotage (principal), WS-03 Traitement et cycle de vie, WS-04 Notifications
**Statut :** 🟡 Livré le 2026-11-07 — **les règles de ce fichier ont déménagé** dans leurs documents propriétaires (tableau de `epic-004-closeout.md`) ; il reste comme l'histoire de l'Epic. Clôture effective après les relectures.
**Objectif** (`PLAN.md`) : le service se pilote et les délais se tiennent.

Tant que l'Epic est ouvert, ce fichier porte ses règles et ses questions ouvertes (`AGENTS.md` §7). Ouvert avant la fermeture des epics 001 à 003, qui n'attendent que leurs relectures : même exception que pour les epics 002 et 003 (`PLAN.md`).

---

## 1. Périmètre — capacités Should du PRD §6

| # | Capacité | Où en est-on |
|---|---|---|
| 12 | **E-mails enrichis** : lien direct vers la demande ; Rejetée : motif + lien pour refaire une demande ; Prête : quoi apporter + lien de téléchargement | Le motif, « quoi apporter » et un lien vers « Mes demandes » existent déjà (US-015) ; **manquent** le lien vers *la* demande, le lien « refaire une demande », le lien de téléchargement |
| 13 | **Tableau de bord** : volumes, répartition par statut, délais, demandes bloquées | Rien (la file a des compteurs par statut) |
| 14 | **Filtrer et rechercher** : statut, type, étudiant, dates, ticket | Filtre par statut seulement (`GET /requests?status=`) |
| 15 | **Expiration automatique** : Soumise au-delà du délai du type → Expirée, e-mail ; 8 jours par défaut ; jamais une demande Reçue | `requests.expected_expiry_at` est calculé à la soumission ; rien ne s'en sert |
| 16 | **Document final** : dépôt par l'agent (à Prête), téléchargement par l'étudiant | La nature `document_final` existe dans `attachments` et n'est jamais effacée (US-014) ; aucune route |
| 17 | **Gérer les types de documents** : ajouter, modifier, désactiver (responsable) | `document_types.active` existe ; aucun écran ni route d'écriture |

**Hors de cet Epic** : statistiques par période, messages, satisfaction, archivage (epic-005, Could).

## 2. Constats (lecture du code au 2026-11-06)

| # | Constat | Statut |
|---|---|---|
| E4-1 | `bll_lifecycle.erase_on_entering` et `_notify` sont prêts pour Expirée : l'expiration doit passer par `change_status(..., erase_kinds=erase_on_entering(EXPIREE))`, conditionnel sur `status = 'soumise'` — une demande reçue entre-temps n'expire donc pas. | Constaté |
| E4-2 | **ADR-007** : expiration vérifiée **à la lecture** et par une **tâche quotidienne GitHub Actions** (l'API gratuite s'endort et ne planifie rien). Aucun workflow planifié n'existe (`.github/workflows/ci.yml` seulement). La tâche doit pouvoir déclencher l'API sans compte utilisateur → Q1. | Constaté |
| E4-3 | `document_types` a `label` (unique), `delay_days`, `requires_study_year`, `active`. `GET /document-types` renvoie les types actifs. Changer un délai pose la question des demandes déjà Soumises → Q4. | Constaté |
| E4-4 | `RequestRepository.list_views` ne filtre que par statut ; la file filtre et compte côté navigateur. | Constaté |
| E4-5 | `bll_notifications._details` couvre déjà le motif et « quoi apporter » ; le lien pointe vers `/mes-demandes`, pas vers une demande précise — il faut une URL par demande (`/mes-demandes?demande=<id>` ou `/mes-demandes/<id>`). | Constaté |
| E4-6 | **Clé Brevo toujours absente en production** : les e-mails de cet Epic (expiration, enrichis) ne partiront qu'après. | Constaté — reporté par le capitaine |
| E4-7 | Le PLAN dit que le téléchargement « passe la demande en Remise » ; le PRD (capacité 10) fait enregistrer la remise **par l'agent**, à la remise de l'original → Q5. | Désaccord PLAN / PRD — **résolu par Q5** (on suit le PRD ; `PLAN.md` corrigé) |

## 3. Questions ouvertes, avec recommandation

| # | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Comment la tâche quotidienne déclenche-t-elle l'expiration ? | Une route interne `POST /api/v1/internal/expire`, protégée par un **jeton partagé** (`CRON_TOKEN`, généré par Render et copié dans un secret GitHub), appelée par un workflow `cron` quotidien (`curl`). Elle réveille l'API et envoie les e-mails depuis l'API, comme les autres. Plutôt que de faire tourner un script avec la chaîne de connexion de Neon dans GitHub (un secret plus sensible, et un second chemin d'envoi d'e-mails). | **Décidé (2026-11-06)** — recommandation retenue |
| Q2 | Qu'est-ce qu'une demande « bloquée » au tableau de bord ? | Une demande **Reçue ou En traitement depuis plus que le délai de son type**, plus les demandes **Soumises qui expirent dans moins de 48 h** (« à prendre en charge »). | **Décidé (2026-11-06)** — recommandation retenue |
| Q3 | Qui voit le tableau de bord ? | Agent et responsable (PRD §6) ; mêmes chiffres pour les deux ; sur une page `/tableau-de-bord`, entrée de menu pour les deux rôles. | **Décidé (2026-11-06)** — recommandation retenue |
| Q4 | Changer le délai d'un type touche-t-il les demandes déjà Soumises ? | **Non** : le délai est figé à la soumission (`expected_expiry_at`), l'étudiant a vu une date ; seules les nouvelles demandes (et une demande Soumise **modifiée**, US-013) prennent le nouveau délai. Désactiver un type le retire du formulaire, sans toucher aux demandes existantes ; pas de suppression. | **Décidé (2026-11-06)** — recommandation retenue |
| Q5 | Le téléchargement du document final passe-t-il la demande en Remise ? | **Non** : on suit le PRD. L'agent dépose le document final à Prête (facultatif, un PDF) ; l'étudiant le télécharge depuis « Mes demandes » et par le lien de l'e-mail « Prête » ; l'agent enregistre toujours la Remise lui-même. Le document final reste téléchargeable après la Remise (il n'est pas effacé, ADR-010). Corriger la phrase du `PLAN.md`. | **Décidé (2026-11-06)** — recommandation retenue |
| Q6 | Filtres : côté serveur ou côté navigateur ? | **Côté serveur** (`GET /requests?status=&type=&q=&from=&to=`), `q` cherchant dans le ticket et le nom de l'étudiant ; dates de soumission, bornes incluses, en heure d'Haïti. Tient quand la file grossit, et le tableau de bord réutilise la même requête. | **Décidé (2026-11-06)** — recommandation retenue |
| Q7 | Répartition | Même règle que l'epic-003 : stories confiées aux coéquipiers, **versions du capitaine construites en parallèle**, la meilleure est retenue. | **Décidé (2026-11-06)** — recommandation retenue |

## 4. Lot de user stories, dans l'ordre de construction

| User story | Titre | Périmètre en une ligne | Workstream | Dépend de |
|---|---|---|---|---|
| **US-016** | Gérer les types de documents | Responsable : liste, ajout, modification (libellé, délai, année requise), désactivation ; page `/types-de-documents` | WS-05 | — |
| **US-017** | Expiration automatique | Expiration à la lecture + route interne protégée + workflow quotidien ; Expirée, pièces effacées, e-mail | WS-03 | — |
| **US-018** | Filtres et recherche | Filtres serveur (statut, type, dates, recherche ticket/étudiant) sur la file de l'agent | WS-05 | — |
| **US-019** | Document final : dépôt et téléchargement | Agent : dépôt d'un PDF à Prête ; étudiant : téléchargement (droits de la demande) | WS-03 | — |
| **US-020** | Tableau de bord | Volumes, répartition par statut, délai moyen de traitement, demandes bloquées (Q2) | WS-05 | US-017 (Expirée), US-018 (requête filtrée) |
| **US-021** | E-mails enrichis | Lien vers la demande, lien « refaire une demande », lien de téléchargement à Prête, e-mail Expirée | WS-04 | US-017, US-019 |

**Ordre** : US-016, US-017, US-018 et US-019 en parallèle (fichiers distincts) → US-020 → US-021.

## 5. Répartition (Q7)

Même règle que l'epic-003 : chaque story est confiée à un porteur, et le capitaine en construit une version en parallèle ; la meilleure est retenue.

| User story | Porteur |
|---|---|
| US-016 Gérer les types de documents | EdiasP |
| US-018 Filtres et recherche | EdiasP |
| US-017 Expiration automatique | wiycleph00 |
| US-021 E-mails enrichis | wiycleph00 |
| US-019 Document final | Guetcheen509 |
| US-020 Tableau de bord | Guetcheen509 |
