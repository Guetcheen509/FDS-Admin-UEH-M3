---
created: 2026-11-07T00:20:00Z
updated: 2026-11-07T01:30:38Z
---

# WS-05 — Pilotage : spécification fonctionnelle

**Ce que couvre ce document.** Le pilotage livré par les epics 004 (US-016, US-018, US-020) et 005 (US-025), au 2026-11-07 : capacités 13, 14, 17 et 18 du PRD §6. **Point de départ** : WS-05 n'existait pas avant l'epic-004 ; ce document couvre tout le Workstream. L'implémentation est dans `technical-specs/ws-tech-05-pilotage.md`.

## 1. Types de documents (responsable)

- Page « Types de documents » (`/types-de-documents`), **pour le responsable seulement**.
- Ajouter un type : libellé (2 à 100 caractères, unique sans tenir compte des majuscules), délai en jours (1 à 365, **8 par défaut**), année d'études demandée ou non.
- Modifier le libellé, le délai, l'année demandée ; **désactiver** ou réactiver. On ne supprime jamais un type.
- Un type désactivé n'est plus proposé aux étudiants, et une soumission avec lui est refusée ; les demandes déjà faites ne changent pas.
- **Changer un délai ne s'applique qu'aux nouvelles demandes** (et à une demande Soumise que l'étudiant modifie) : l'échéance d'une demande est fixée à sa soumission, l'étudiant l'a vue.

## 2. Filtres et recherche (file de l'agent)

- Au-dessus de la file : recherche (une partie du ticket, du prénom ou du nom de l'étudiant, **sans tenir compte des majuscules ni des accents**), type de document, dates de soumission « à partir du » / « jusqu'au » (**jours d'Haïti, bornes incluses**), et « Effacer les filtres ». Les boutons de statut restent, avec leurs compteurs.
- Les critères se combinent ; « Aucune demande ne correspond à ces critères. » quand rien ne sort.
- Une date mal écrite, une date de début après la date de fin ou un type inconnu sont refusés.

## 3. Tableau de bord (agent et responsable)

- Page « Tableau de bord » (`/tableau-de-bord`), **mêmes chiffres pour l'agent et le responsable** ; le responsable y arrive après connexion.
- Quatre chiffres : demandes au total, soumises ces 7 et 30 derniers jours, **délai moyen jusqu'à « Prête »** (en jours, depuis la soumission ; « — » sans donnée).
- Répartition par statut (les huit statuts).
- **Demandes bloquées** : Reçues ou En traitement dont le délai du type est dépassé (depuis la soumission).
- **À prendre en charge** : Soumises qui expirent dans moins de 48 h si personne n'en accuse réception.
- Les demandes en retard sont expirées avant le calcul (WS-03 §4). Un étudiant n'a pas accès au tableau de bord.

## 4. Statistiques et rapport (responsable) — US-025

- Page « Statistiques » (`/statistiques`), **pour le responsable seulement**.
- Période (du / au, jours d'Haïti, sur la date de soumission) et type de document ; les archives sont comprises.
- Chiffres : nombre de demandes, répartition par statut, délai moyen jusqu'à « Prête », **demandes en retard** (expirées, ou reçues / en traitement au-delà de l'échéance), nombre d'évaluations et **taux d'étudiants satisfaits** (notes 4 ou 5, WS-06 §2), rappelé face à l'objectif de 80 % du PRD §11.
- **« Télécharger le rapport (CSV) »** : les mêmes chiffres, puis une ligne par demande de la période (ticket, type, statut, soumise le, prête le), lisible dans un tableur français. **Aucun nom ni e-mail d'étudiant.**
