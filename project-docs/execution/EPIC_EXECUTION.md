---
created: 2026-09-08T17:38:40Z
updated: 2026-11-16T02:07:32Z
---

# EPIC_EXECUTION.md — FDS_ADMIN-UEH

**Répond à :** quel est le statut de chaque user story, à l'instant ?
**Dépend de :** `PLAN.md` pour les noms des Epics.

> **Statut : suivi dérivé, non rédigé par réflexion.** Ce fichier se remplit de lui-même à mesure que les Epics de `PLAN.md` sont travaillés et que les user stories se closent — il n'y a rien à rédiger à l'avance ici.
>
> **Contrôle à exécuter, et non contenu à imaginer :**
> 1. Ce tableau est-il encore vrai à l'instant, ou le statut d'une user story a-t-il changé sans que ce fichier soit mis à jour ?
> 2. Chaque Epic de `PLAN.md` a-t-il une section correspondante ici, dans le même ordre ?

---

## Epic 1 — epic-001-socle-et-squelette

**Workstream :** WS-00 Socle technique (plus une tranche de WS-02 Dépôt des demandes et de WS-03 Traitement et cycle de vie, pour le squelette ambulant)
**Statut :** 🟡 En cours — ouvert le 2026-11-05 ; lot validé, US-001 créée ; Q6 et Q7 de l'affinage restent à trancher
**Milestone GitHub :** `epic-001-socle-et-squelette` (n° 1)

Une application presque vide mais **déployée**, où une demande traverse tout le système : dépôt structuré, scaffolds, contrôles d'architecture, CI, déploiement sur Vercel, Render et Neon, puis le squelette ambulant (soumission, traitement, obtention) sans authentification réelle. Spécifications du Workstream : `functional-specs/ws-func-00-*.md` et `technical-specs/ws-tech-00-*.md`, écrites à la clôture.

**Affinage, règles et questions ouvertes de l'Epic** : [`epic-001-refinement.md`](epic-001-socle-et-squelette/epic-001-refinement.md) — à lire avant toute story de cet Epic.

**Ordre de construction** : US-001 → US-002 et US-003 (en parallèle) → US-004 → US-005.

| User story | Titre | Statut | Spec |
|---|---|---|---|
| US-001 | Structure du dépôt, scaffolds et contrôles d'architecture | 🔵 En revue | [US-001.md](epic-001-socle-et-squelette/US-001.md) |
| US-002 | Intégration continue | 🔵 En revue | [US-002.md](epic-001-socle-et-squelette/US-002.md) |
| US-003 | Premier déploiement | 🔵 En revue (en production) | [US-003.md](epic-001-socle-et-squelette/US-003.md) |
| US-004 | Squelette — soumission d'une demande | 🔵 En revue (en production) | [US-004.md](epic-001-socle-et-squelette/US-004.md) |
| US-005 | Squelette — traitement et suivi | 🔵 En revue | [US-005.md](epic-001-socle-et-squelette/US-005.md) |

---

## Epic 2 — epic-002-comptes-et-acces

**Workstream :** WS-01 Comptes et accès (et le contrôle d'accès des routes de WS-02 et WS-03 déjà construites)
**Statut :** 🟡 En cours — ouvert le 2026-11-06 par exception (`PLAN.md`) ; **les cinq stories sont livrées et en production** ; clôture préparée (`epic-002-comptes-et-acces/epic-002-closeout.md`), en attente des relectures
**Milestone GitHub :** `epic-002-comptes-et-acces` (n° 2)

Chacun se connecte avec son vrai compte et ne voit que ce que son rôle permet : inscription de l'étudiant avec matricule, connexion par JWT de 8 h, blocage après 5 échecs, mot de passe oublié, comptes du personnel créés par l'administrateur du système, contrôle 401 / 403 / 404 sur toutes les routes, fin des utilisateurs émulés du squelette. Spécifications du Workstream : `functional-specs/ws-func-01-*.md` et `technical-specs/ws-tech-01-*.md`, écrites à la clôture.

**Affinage, règles et questions ouvertes de l'Epic** : [`epic-002-refinement.md`](epic-002-comptes-et-acces/epic-002-refinement.md) — à lire avant toute story de cet Epic.

| User story | Titre | Statut | Spec |
|---|---|---|---|
| US-006 | Inscription d'un étudiant | 🔵 En revue (en production) | [US-006.md](epic-002-comptes-et-acces/US-006.md) |
| US-007 | Connexion, déconnexion et blocage | 🔵 En revue (en production) | [US-007.md](epic-002-comptes-et-acces/US-007.md) |
| US-008 | Comptes du personnel par l'administrateur du système | 🔵 En revue (en production) | [US-008.md](epic-002-comptes-et-acces/US-008.md) |
| US-009 | Contrôle d'accès sur toutes les routes | 🔵 En revue (en production) | [US-009.md](epic-002-comptes-et-acces/US-009.md) |
| US-010 | Mot de passe oublié | 🔵 En revue (en production) — **à faire : clé Brevo dans Render** (e-mail pas encore envoyé) | [US-010.md](epic-002-comptes-et-acces/US-010.md) |

---

## Epic 3 — epic-003-demandes-et-traitement

**Workstream :** WS-02 Dépôt des demandes, WS-03 Traitement et cycle de vie, WS-04 Notifications
**Statut :** 🟡 Livré le 2026-11-06 (PR #36 et #41, en production) — clôture préparée, en attente des relectures : [`epic-003-closeout.md`](epic-003-demandes-et-traitement/epic-003-closeout.md)
**Ordre de construction** : US-011, US-012 et US-015 en parallèle → US-013 et US-014. **Versions de secours** du capitaine en PR brouillon jusqu'à 21 h (heure d'Haïti) : voir l'affinage § 4.
**Milestone GitHub :** `epic-003-demandes-et-traitement` (n° 3)

Une demande réelle va de la soumission à la remise, avec tous ses cas d'erreur : carte d'étudiant et pièces jointes, modification et annulation tant qu'elle est Soumise, rejet avec motif obligatoire, suppression des pièces à tout statut final (ADR-010), e-mail à chaque changement de statut. Spécifications : `ws-func-02`, `ws-func-03`, `ws-func-04` et leurs pendants techniques, écrites à la clôture.

**Affinage, règles, questions ouvertes et répartition** : [`epic-003-refinement.md`](epic-003-demandes-et-traitement/epic-003-refinement.md).

| User story | Titre | Statut | Spec |
|---|---|---|---|
| US-011 | Carte d'étudiant et pièces jointes | 🔵 Fusionnée, en attente de relecture (PR #36) — porteur : Guetcheen509 | [US-011.md](epic-003-demandes-et-traitement/US-011.md) |
| US-012 | Rejet avec motif obligatoire | 🔵 Fusionnée, en attente de relecture (PR #41, version du capitaine) — porteur : EdiasP | [US-012.md](epic-003-demandes-et-traitement/US-012.md) |
| US-013 | Modifier et annuler sa demande | 🔵 Fusionnée, en attente de relecture (PR #41, version du capitaine) — porteur : EdiasP | [US-013.md](epic-003-demandes-et-traitement/US-013.md) |
| US-014 | Suppression des pièces à tout statut final | 🔵 Fusionnée, en attente de relecture (PR #41, version du capitaine) — porteur : wiycleph00 | [US-014.md](epic-003-demandes-et-traitement/US-014.md) |
| US-015 | E-mail à chaque changement de statut | 🔵 Fusionnée, en attente de relecture (PR #41, version du capitaine) — porteur : wiycleph00 | [US-015.md](epic-003-demandes-et-traitement/US-015.md) |

---

## Epic 4 — epic-004-pilotage-et-delais

**Workstream :** WS-05 Pilotage (principal), WS-03 Traitement et cycle de vie, WS-04 Notifications
**Statut :** 🟡 Livré le 2026-11-07 (PR #50 à #53, #55, #56, en production) — clôture préparée, en attente des relectures : [`epic-004-closeout.md`](epic-004-pilotage-et-delais/epic-004-closeout.md)
**Ordre de construction** : US-016, US-017, US-018 et US-019 en parallèle → US-020 → US-021.
**Milestone GitHub :** `epic-004-pilotage-et-delais` (n° 4)

Le service se pilote et les délais se tiennent : gestion des types de documents et de leurs délais, expiration automatique (ADR-007), filtres et recherche, document final, tableau de bord, e-mails enrichis. Spécifications : `ws-func-05` / `ws-tech-05` à écrire à la clôture ; mises à jour de `ws-func-03`, `ws-func-04` et de leurs pendants techniques.

**Affinage, règles, questions ouvertes et répartition** : [`epic-004-refinement.md`](epic-004-pilotage-et-delais/epic-004-refinement.md).

| User story | Titre | Statut | Spec |
|---|---|---|---|
| US-016 | Gérer les types de documents | 🔵 Fusionnée, en attente de relecture (PR #50) — porteur : EdiasP | [US-016.md](epic-004-pilotage-et-delais/US-016.md) |
| US-017 | Expiration automatique | 🔵 Fusionnée, en attente de relecture (PR #51) — porteur : wiycleph00 | [US-017.md](epic-004-pilotage-et-delais/US-017.md) |
| US-018 | Filtres et recherche | 🔵 Fusionnée, en attente de relecture (PR #52) — porteur : EdiasP | [US-018.md](epic-004-pilotage-et-delais/US-018.md) |
| US-019 | Document final : dépôt et téléchargement | 🔵 Fusionnée, en attente de relecture (PR #53) — porteur : Guetcheen509 | [US-019.md](epic-004-pilotage-et-delais/US-019.md) |
| US-020 | Tableau de bord | 🔵 Fusionnée, en attente de relecture (PR #55) — porteur : Guetcheen509 | [US-020.md](epic-004-pilotage-et-delais/US-020.md) |
| US-021 | E-mails enrichis | 🔵 Fusionnée, en attente de relecture (PR #56) — porteur : wiycleph00 | [US-021.md](epic-004-pilotage-et-delais/US-021.md) |

---

## Epic 5 — epic-005-complements

**Workstream :** WS-06 Échanges et satisfaction (principal), WS-05 Pilotage, WS-03 Traitement et cycle de vie
**Statut :** 🟡 Livré le 2026-11-07 (PR #63 à #66, en production) — clôture préparée, en attente des relectures : [`epic-005-closeout.md`](epic-005-complements/epic-005-closeout.md)
**Ordre de construction** : US-022, US-023 et US-024 en parallèle → US-025.
**Milestone GitHub :** `epic-005-complements` (n° 5)

Mesurer la satisfaction et enrichir le suivi : archivage, messages, évaluation de satisfaction, statistiques et rapports. Spécifications : `ws-func-06` / `ws-tech-06` à écrire à la clôture ; compléments à `ws-func-03` et `ws-func-05`.

**Affinage, règles, questions ouvertes et répartition** : [`epic-005-refinement.md`](epic-005-complements/epic-005-refinement.md).

| User story | Titre | Statut | Spec |
|---|---|---|---|
| US-022 | Archivage automatique | 🔵 Fusionnée, en attente de relecture (PR #63) — porteur : EdiasP | [US-022.md](epic-005-complements/US-022.md) |
| US-023 | Messages sur une demande | 🔵 Fusionnée, en attente de relecture (PR #64) — porteur : wiycleph00 | [US-023.md](epic-005-complements/US-023.md) |
| US-024 | Évaluation de satisfaction | 🔵 Fusionnée, en attente de relecture (PR #65) — porteur : EdiasP | [US-024.md](epic-005-complements/US-024.md) |
| US-025 | Statistiques et rapports | 🔵 Fusionnée, en attente de relecture (PR #66) — porteur : Guetcheen509 | [US-025.md](epic-005-complements/US-025.md) |
| US-026 | Photo du campus bien visible en fond | 🔵 En revue (version du capitaine) — porteur : Guetcheen509 | [US-026.md](epic-005-complements/US-026.md) |
| US-027 | Boutons bien alignés sur téléphone | 🔵 En revue (version du capitaine) — porteur : Guetcheen509 | [US-027.md](epic-005-complements/US-027.md) |
| US-028 | Déploiement continu sur la VM Proxmox de la Fac | 🔵 Fusionnée et déployée sur la VM (PR #75), en attente de relecture — porteur : Guetcheen509 | [US-028.md](epic-005-complements/US-028.md) |
| US-029 | Présentation du service dans le panneau latéral de l'accueil | 🔵 Fusionnée et déployée (PR #77), en attente de relecture — porteur : Guetcheen509 | [US-029.md](epic-005-complements/US-029.md) |
| US-030 | Bouton « Retour » sur chaque page et accueil centré | 🔵 En revue — porteur : Guetcheen509 | [US-030.md](epic-005-complements/US-030.md) |

---

Les Epics suivants ajouteront ici leur section, dans l'ordre de `PLAN.md`, à leur ouverture.

---

*EPIC_EXECUTION.md — FDS_ADMIN-UEH.*
