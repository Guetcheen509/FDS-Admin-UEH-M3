---
created: 2026-11-06T15:25:00Z
updated: 2026-11-06T17:47:43Z
---

# WS-01 — Comptes et accès : spécification fonctionnelle

**Ce que couvre ce document.** Le comportement des comptes et des droits livré par l'epic-002 (US-006 à US-010), au 2026-11-06 : capacités 1 et 2 du PRD §6, modèle d'accès du PRD §5 et §9. L'implémentation est dans `technical-specs/ws-tech-01-comptes-et-acces.md`. **Point de départ** : WS-01 n'existait pas avant l'epic-002 ; ce document couvre tout le Workstream.

## 1. Les comptes

| Compte | Comment il naît | Comment l'accès est retiré |
|---|---|---|
| **Étudiant** | Le visiteur s'inscrit lui-même sur `/inscription` : prénom, nom, e-mail, **matricule**, mot de passe (deux fois) | — |
| **Agent administratif**, **Responsable administratif** | L'**administrateur du système** les crée avec un script, hors de l'application (README § Administrateur du système). Aucun écran ne le permet | Le même script change leur mot de passe |

**Règles de saisie** (inscription et script) : prénom et nom non vides ; e-mail valide, **unique sans tenir compte des majuscules** ; matricule de 3 à 50 caractères (lettres, chiffres, tirets), unique ; mot de passe d'**au moins 8 caractères**. L'inscription crée **toujours** un étudiant, quoi qu'envoie le navigateur. L'adresse e-mail n'est pas vérifiée (la carte d'étudiant, contrôlée par l'agent, prouve l'identité — PRD §2).

| Refus | Message |
|---|---|
| Mot de passe trop court | « Le mot de passe doit compter au moins 8 caractères. » |
| E-mail invalide | « Cette adresse e-mail n'est pas valide. » |
| Prénom ou nom vide | « Indiquez votre prénom et votre nom. » |
| Matricule hors format | « Le matricule doit compter de 3 à 50 caractères : lettres, chiffres ou tirets. » |
| E-mail déjà pris | « Un compte existe déjà avec cette adresse e-mail. » |
| Matricule déjà pris | « Ce matricule est déjà utilisé par un compte. » |

## 2. Connexion et session

- Une **seule page de connexion** (`/connexion`, maquette A.1) pour les trois rôles ; après connexion, l'étudiant arrive sur « Mes demandes », l'agent et le responsable sur la file des demandes.
- La session dure **8 heures** ; ensuite, il faut se reconnecter. « Se déconnecter » (en haut à droite) ferme la session.
- **E-mail inconnu ou mauvais mot de passe : le même message**, « Adresse e-mail ou mot de passe incorrect. », pour ne pas révéler quels comptes existent.
- **Blocage** : au **5ᵉ échec consécutif**, le compte est bloqué **15 minutes**, même avec le bon mot de passe ensuite : « Trop de tentatives : ce compte est bloqué pour 15 minutes. Réessayez dans N minutes. ». Une connexion réussie, la fin du blocage, ou un changement de mot de passe remettent le compteur à zéro.

## 3. Mot de passe oublié

1. « Mot de passe oublié ? » sur la connexion → l'utilisateur saisit son e-mail.
2. La page répond **toujours la même chose**, que l'adresse ait un compte ou non.
3. Si le compte existe, un e-mail en français part avec un lien **valable 1 heure et utilisable une seule fois** ; une nouvelle demande annule le lien précédent.
4. Le lien ouvre « Nouveau mot de passe » ; après l'enregistrement, l'utilisateur se connecte avec le nouveau mot de passe. Un lien déjà utilisé ou expiré : « Ce lien n'est plus valable. Demandez-en un nouveau. ».
5. Expéditeur : l'adresse Gmail du capitaine (décision de l'équipe, `SOLUTION_DESIGN.md` ADR-006).

## 4. Qui voit et fait quoi

| | Visiteur | Étudiant | Agent | Responsable |
|---|---|---|---|---|
| Accueil, connexion, inscription, mot de passe oublié | ✓ | ✓ | ✓ | ✓ |
| Soumettre une demande | — | à son nom | — | — |
| Voir ses demandes | — | les siennes seulement | — | — |
| Voir la file et le détail de toute demande | — | — | ✓ | ✓ en lecture seule |
| Faire avancer une demande | — | — | ✓ (il est l'auteur dans l'historique) | — |

- Un visiteur qui ouvre une page privée est renvoyé vers la connexion ; un utilisateur qui ouvre la page d'un autre rôle est renvoyé vers son propre espace.
- Un étudiant qui tente d'ouvrir la demande d'un autre reçoit « Cette demande n'existe pas. » : l'existence de la demande n'est pas révélée.
- Le responsable voit « Demandes du service » et « Lecture seule : seul un agent administratif fait avancer une demande. ».
- Le menu de gauche dépend du rôle : étudiant — Mes demandes, Nouvelle demande ; agent et responsable — File de demandes.
