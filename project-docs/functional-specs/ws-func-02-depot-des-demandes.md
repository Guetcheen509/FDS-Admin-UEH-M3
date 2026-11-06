---
created: 2026-11-06T23:10:00Z
updated: 2026-11-06T23:07:10Z
---

# WS-02 — Dépôt des demandes : spécification fonctionnelle

**Ce que couvre ce document.** Le comportement du dépôt livré par les epics 001 (US-004, squelette) et 003 (US-011, US-013), au 2026-11-06 : capacités 3 à 7 du PRD §6. L'implémentation est dans `technical-specs/ws-tech-02-depot-des-demandes.md`. Les droits d'accès sont dans `ws-func-01-comptes-et-acces.md` §4.

## 1. Soumettre une demande (`/nouvelle-demande`, maquette A.2)

- L'étudiant connecté choisit le **type de document** ; l'**année d'études** n'est demandée que pour les types qui l'exigent (relevé de notes).
- Il joint **sa carte d'étudiant (obligatoire)** et, s'il le veut, des **pièces justificatives**.
- Il reçoit aussitôt un **numéro de ticket** `FDS-<2 lettres du prénom>-<AAAAMMJJ>-<NNN>` (date d'Haïti, compteur du jour), et un e-mail d'accusé de réception (WS-04).
- La demande naît au statut **Soumise**, avec une date d'expiration prévue : date de soumission + délai du type.

## 2. Fichiers

| Règle | Valeur |
|---|---|
| Formats | PDF, JPG, PNG — reconnus **au contenu** du fichier, jamais à son nom |
| Taille | **4 Mo** au plus par fichier ; un fichier vide est refusé |
| Nombre | **5 fichiers** au plus par demande, carte comprise |
| Carte | exactement une, obligatoire |

Chaque refus (carte absente, fichier vide, trop lourd, de type refusé, fichiers trop nombreux) répond 422 avec un message propre, affiché sous le formulaire. Le formulaire refuse déjà localement un fichier trop lourd, une extension inconnue ou un fichier de trop ; **le serveur refait tous ces contrôles**.

Les fichiers sont des **données personnelles** : seuls l'étudiant propriétaire et le personnel peuvent les ouvrir (404 pour tout autre), et le navigateur ne les met jamais en cache. Une pièce effacée (WS-03 §3) reste listée, avec sa date de suppression ; l'ouvrir répond « supprimée le … » (410).

## 3. Modifier ou annuler (tant que Soumise)

- Sur « Mes demandes », une demande **Soumise** montre **Modifier** et **Annuler la demande**. Dès que l'agent en accuse réception (Reçue), ces boutons disparaissent, et le serveur refuse toute tentative : « Une demande ne se modifie ou ne s'annule que tant qu'elle est Soumise. » (409).
- **Modifier** : changer le type, l'année, la carte, les pièces. Une nouvelle carte remplace l'ancienne ; de nouvelles pièces remplacent toutes les anciennes. Le **ticket ne change pas** ; l'expiration prévue est recalculée avec le délai du nouveau type. Le statut ne change pas, et **l'historique ne garde que les changements de statut** : la modification n'y paraît pas.
- **Annuler** (après confirmation) : la demande passe au statut final **Annulée** ; la carte et les pièces sont effacées (WS-03 §3) ; l'étudiant reçoit un e-mail.
- Si l'agent accuse réception au même instant, une seule des deux actions gagne ; l'autre est refusée (409), jamais les deux.

## 4. Mes demandes

L'étudiant voit **ses** demandes seulement, la plus récente d'abord ; pour chacune : ticket, type, statut, frise des étapes, historique (« Vous » ou « Agent administratif »), pièces. Une demande **Prête** affiche « Votre document est prêt. » ; une demande **Rejetée** affiche le motif et le lien « Faire une nouvelle demande ».
