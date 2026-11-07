---
created: 2026-11-07T01:30:00Z
updated: 2026-11-07T01:30:38Z
---

# WS-06 — Échanges et satisfaction : spécification fonctionnelle

**Ce que couvre ce document.** Les messages et l'évaluation de satisfaction livrés par l'epic-005 (US-023, US-024), au 2026-11-07 : capacités 19 et 20 du PRD §6. **Point de départ** : WS-06 n'existait pas avant l'epic-005 ; ce document couvre tout le Workstream. L'implémentation est dans `technical-specs/ws-tech-06-echanges-et-satisfaction.md`.

## 1. Messages sur une demande

- Chaque demande a un fil de messages : « Messages avec le secrétariat » sur « Mes demandes », « Messages » dans le panneau de l'agent.
- **L'étudiant de la demande et l'agent écrivent** ; le **responsable lit** sans écrire ; un autre étudiant ne voit rien (la demande « n'existe pas »).
- Texte seul, **1 000 caractères** au plus (un compteur l'affiche) ; un message vide est refusé. Pas de pièce jointe.
- On peut écrire tant que la demande **n'est pas archivée**, y compris après un rejet (pour s'expliquer) ; une archive est en lecture seule.
- Quand **l'agent** écrit, l'étudiant reçoit un e-mail « nouveau message » avec le lien vers la demande — **jamais le texte du message**. Quand l'étudiant écrit, aucun e-mail : l'agent voit le message à la prochaine ouverture.
- Pas de temps réel : le fil se rafraîchit toutes les 30 secondes (`SOLUTION_DESIGN.md` §8).

## 2. Évaluation de satisfaction

- Quand sa demande est **Remise**, l'étudiant voit « Êtes-vous satisfait du traitement de votre demande ? » : une **note de 1 à 5** (étoiles, utilisables au clavier) et un commentaire facultatif de **500 caractères**.
- **Une seule fois** par demande ; ni avant la Remise, ni sur une archive. Le personnel ne note pas ; il voit l'évaluation sur le détail.
- **« Satisfait » = 4 ou 5.** Le taux de satisfaits est l'indicateur du `PRD.md` §11 (objectif : au moins 80 %), affiché dans les statistiques du responsable (WS-05 §4).
