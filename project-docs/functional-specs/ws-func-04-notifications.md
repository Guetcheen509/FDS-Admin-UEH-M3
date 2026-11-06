---
created: 2026-11-06T22:58:00Z
updated: 2026-11-06T23:07:26Z
---

# WS-04 — Notifications : spécification fonctionnelle

**Ce que couvre ce document.** Les e-mails livrés par les epics 002 (US-010, mot de passe oublié) et 003 (US-015), au 2026-11-06 : capacité 11 du PRD §6. Les e-mails enrichis (capacité 12) viendront avec l'epic-004. L'implémentation est dans `technical-specs/ws-tech-04-notifications.md`.

## 1. Qui reçoit quoi

L'**étudiant** reçoit un e-mail en français :

| Moment | Objet | Contenu en plus |
|---|---|---|
| Soumission | `FDS Admin — <ticket> : Soumise` | conserver le numéro de ticket |
| Reçue, En traitement | `... : Reçue`, `... : En traitement` | — |
| Prête | `... : Prête` | ce qu'il faut apporter au secrétariat |
| Remise | `... : Remise` | — |
| Rejetée | `... : Rejetée` | **le motif** |
| Annulée | `... : Annulée` | — |

Chaque e-mail rappelle le type de document, le ticket et le statut, et donne le lien vers « Mes demandes ». **Jamais de pièce jointe ni de contenu de fichier.** Le mot de passe oublié a son propre e-mail (`ws-func-01-comptes-et-acces.md` §3).

## 2. Règles

- L'e-mail part **après** la réponse : personne n'attend l'envoi, et **une panne d'envoi ne fait jamais échouer l'action**.
- Une action refusée (transition interdite, conflit) n'envoie rien.
- Modifier une demande Soumise n'envoie rien : le statut ne change pas.
- Le personnel ne reçoit pas d'e-mail.
- Expéditeur : l'adresse du capitaine (ADR-013).

## 3. En production

Les e-mails ne partent que si `BREVO_API_KEY` est posée dans Render (ou, à défaut, un mot de passe SMTP). Au 2026-11-06, **la clé n'est pas posée** : l'application fonctionne, mais n'envoie rien (`epic-003-closeout.md`).
