---
created: 2026-11-06T22:58:00Z
updated: 2026-11-06T23:07:26Z
---

# WS-03 — Traitement et cycle de vie : spécification fonctionnelle

**Ce que couvre ce document.** Le comportement du traitement livré par les epics 001 (US-005), 002 (US-009) et 003 (US-012, US-014), au 2026-11-06 : capacités 8 à 10 du PRD §6 et la règle ADR-010. L'expiration, le document final et l'archivage (capacités 15, 16, 21) viendront avec les epics 004 et 005. L'implémentation est dans `technical-specs/ws-tech-03-traitement-et-cycle-de-vie.md`.

## 1. Les statuts et qui les donne

| Transition | Qui | Bouton |
|---|---|---|
| Soumise → Reçue | agent | « Accuser réception » |
| Reçue → En traitement | agent | « Démarrer le traitement » |
| En traitement → Prête | agent | « Marquer prête » |
| Prête → Remise | agent | « Enregistrer la remise » |
| Reçue ou En traitement → Rejetée | agent | « Rejeter avec ce motif » |
| Soumise → Annulée | étudiant | « Annuler la demande » (WS-02 §3) |

- Une demande n'avance que **d'une étape à la fois, dans l'ordre** ; sauter une étape ou revenir en arrière est refusé (409).
- **Remise, Rejetée, Annulée** (et Expirée, à venir) sont **finaux** : plus aucune action. Le panneau affiche « Demande terminée : aucune action possible. »
- Le **responsable** voit tout, en lecture seule. Chaque changement ajoute une ligne à l'historique avec son auteur et l'heure.
- Si deux personnes agissent sur la même demande en même temps, la seconde reçoit « Cette demande vient d'être modifiée par quelqu'un d'autre. Rechargez la page. » (409).

## 2. Rejet

- Seul l'**agent** rejette, et seulement une demande **Reçue ou En traitement** (décision Q2) ; jamais une demande Soumise, Prête ou finale.
- Le **motif est obligatoire** (« Indiquez le motif du rejet. »), 500 caractères au plus ; les espaces superflus sont retirés.
- L'étudiant voit le motif sur « Mes demandes » et le reçoit par e-mail (WS-04).

## 3. Effacement des pièces à tout statut final (ADR-010)

- Quand une demande devient **Remise, Rejetée, Annulée** (ou Expirée), sa **carte** et ses **pièces justificatives** sont effacées, dans le même geste que le changement de statut.
- **La trace reste** : nom, taille, date de dépôt et date de suppression restent affichés ; ouvrir la pièce répond « supprimée le … ».
- Le **document final** (epic-004) n'est jamais effacé à ce moment-là.
- Un changement refusé n'efface rien.
