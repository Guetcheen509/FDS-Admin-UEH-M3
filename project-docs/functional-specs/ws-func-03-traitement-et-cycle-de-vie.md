---
created: 2026-11-06T22:58:00Z
updated: 2026-11-07T01:30:38Z
---

# WS-03 — Traitement et cycle de vie : spécification fonctionnelle

**Ce que couvre ce document.** Le comportement du traitement livré par les epics 001 (US-005), 002 (US-009), 003 (US-012, US-014) 004 (US-017, US-019) et 005 (US-022), au 2026-11-07 : capacités 8 à 10, 15, 16 et 21 du PRD §6 et la règle ADR-010. L'implémentation est dans `technical-specs/ws-tech-03-traitement-et-cycle-de-vie.md`.

## 1. Les statuts et qui les donne

| Transition | Qui | Bouton |
|---|---|---|
| Soumise → Reçue | agent | « Accuser réception » |
| Reçue → En traitement | agent | « Démarrer le traitement » |
| En traitement → Prête | agent | « Marquer prête » |
| Prête → Remise | agent | « Enregistrer la remise » |
| Reçue ou En traitement → Rejetée | agent | « Rejeter avec ce motif » |
| Soumise → Annulée | étudiant | « Annuler la demande » (WS-02 §3) |
| Soumise → Expirée | système (« Système » dans l'historique) | — (§4) |

- Une demande n'avance que **d'une étape à la fois, dans l'ordre** ; sauter une étape ou revenir en arrière est refusé (409).
- **Remise, Rejetée, Annulée, Expirée** sont **finaux** : plus aucune action. Le panneau affiche « Demande terminée : aucune action possible. »
- Le **responsable** voit tout, en lecture seule. Chaque changement ajoute une ligne à l'historique avec son auteur et l'heure.
- Si deux personnes agissent sur la même demande en même temps, la seconde reçoit « Cette demande vient d'être modifiée par quelqu'un d'autre. Rechargez la page. » (409).

## 2. Rejet

- Seul l'**agent** rejette, et seulement une demande **Reçue ou En traitement** (décision Q2) ; jamais une demande Soumise, Prête ou finale.
- Le **motif est obligatoire** (« Indiquez le motif du rejet. »), 500 caractères au plus ; les espaces superflus sont retirés.
- L'étudiant voit le motif sur « Mes demandes » et le reçoit par e-mail (WS-04).

## 3. Effacement des pièces à tout statut final (ADR-010)

- Quand une demande devient **Remise, Rejetée, Annulée ou Expirée**, sa **carte** et ses **pièces justificatives** sont effacées, dans le même geste que le changement de statut.
- **La trace reste** : nom, taille, date de dépôt et date de suppression restent affichés ; ouvrir la pièce répond « supprimée le … ».
- Le **document final** (§5) n'est jamais effacé à ce moment-là.
- Un changement refusé n'efface rien.

## 4. Expiration automatique (US-017)

- Une demande **Soumise** dont l'échéance (soumission + délai de son type, figé à la soumission) est atteinte devient **Expirée** : statut final, carte et pièces effacées (§3), e-mail à l'étudiant (WS-04).
- Une demande **Reçue, En traitement ou Prête n'expire jamais**, même en retard : elle apparaît alors comme « bloquée » au tableau de bord (WS-05).
- L'expiration a lieu **dès qu'on affiche** la demande (file, « Mes demandes », détail, tableau de bord) **et** chaque matin par une tâche planifiée, pour qu'une demande que personne n'ouvre expire aussi et que l'e-mail parte. Une demande n'expire — et l'e-mail ne part — qu'une fois.

## 5. Document final (US-019)

- Sur une demande **Prête**, l'agent peut déposer le document final : **un PDF**, 4 Mo au plus. Un nouveau dépôt remplace le précédent. C'est facultatif.
- L'étudiant le télécharge depuis « Mes demandes » (« Télécharger le document ») ; il reçoit un e-mail au dépôt (WS-04).
- **Télécharger ne vaut pas Remise** (décision Q5 de l'epic-004) : l'agent enregistre toujours la Remise lui-même, au retrait de l'original.
- Le document final reste téléchargeable après la Remise ; la carte et les pièces, elles, sont effacées.

## 6. Archivage (US-022)

- Une demande à un **statut final** (Remise, Rejetée, Annulée, Expirée) depuis **plus de 6 mois** (183 jours après son dernier changement) est **archivée** : elle sort de la file et de « Mes demandes » et passe dans l'onglet **« Archives »**, avec les mêmes droits.
- Une archive est en **lecture seule** : ni action, ni message, ni évaluation. **Rien n'est supprimé** (la purge est manuelle, par l'administrateur du système).
- Le tableau de bord et les statistiques comptent toujours les archives.
- L'archivage est **calculé à chaque affichage** : aucune tâche planifiée.
