---
created: 2026-11-06T02:16:00Z
updated: 2026-11-06T15:24:57Z
---

# Affinage de l'Epic 002 — epic-002-comptes-et-acces

**Workstream :** WS-01 Comptes et accès, plus le contrôle d'accès des routes déjà construites de WS-02 et WS-03
**Statut :** 🟡 Ouvert le 2026-11-06 (par exception, `PLAN.md`) — lot de user stories et recommandations **validés par l'équipe le 2026-11-06**
**Objectif** (`PLAN.md`) : chacun se connecte avec son vrai compte et ne voit que ce que son rôle permet.

Tant que l'Epic est ouvert, ce fichier porte ses règles et ses questions ouvertes (`AGENTS.md` §7).

---

## 1. Périmètre, de bout en bout

Capacités du PRD §6 : **1** (créer un compte, se connecter, se déconnecter) et **2** (mot de passe oublié), toutes deux Must ; modèle d'accès du PRD §5 et §9 ; règles de `NFR.md` § Sécurité et de `SOLUTION_DESIGN.md` §7.

À la fin de l'Epic :
1. Un visiteur crée un compte **étudiant** (nom, prénom, e-mail, **matricule**, mot de passe de 8 caractères minimum, haché avec bcrypt) ; aucun écran ne crée de compte d'agent ou de responsable.
2. Chacun se connecte par e-mail et mot de passe et reçoit un **JWT HS256 valable 8 h** (identifiant et rôle seulement) ; il se déconnecte. Après **5 échecs**, le compte est **bloqué 15 minutes**.
3. « Mot de passe oublié » envoie un **lien à usage unique valable 1 h** (jeton stocké haché).
4. L'**administrateur du système** crée les comptes d'agent et de responsable, et change leur mot de passe, par un **script** (hors de l'application).
5. **Chaque route** vérifie dans l'ordre : jeton (401), rôle (403), propriété (404). L'étudiant ne voit que ses demandes ; seul l'agent fait avancer une demande ; le responsable lit sans rien modifier.
6. Les **utilisateurs émulés** du squelette (étudiant matricule 999, agent démo) disparaissent ; le frontend n'a plus de liens « (démo) » et redirige chaque rôle vers son espace.

## 2. Constats (lecture du code au 2026-11-06)

| # | Constat | Statut |
|---|---|---|
| E2-1 | La table `users` a déjà `email` (unique), `student_number` (unique), `password_hash` (nullable), `role` (CHECK) et `created_at`. Il lui manque le **nombre d'échecs**, la **date de fin de blocage** et le **jeton de réinitialisation haché** avec son expiration (`SOLUTION_DESIGN.md` §6) : une migration `0003`. | Constaté |
| E2-2 | Aucune dépendance d'authentification : il faut `pyjwt` et `bcrypt` côté backend. | Constaté |
| E2-3 | `bll_requests.submit_request` et `bll_lifecycle.list_my_requests` / `advance_request` utilisent `get_demo_student` / `get_demo_agent` : ce sont les points exacts où l'utilisateur connecté remplace l'utilisateur émulé. | Constaté |
| E2-4 | `GET /requests` et `GET /requests/{id}` ne filtrent rien : aujourd'hui, n'importe qui lit toutes les demandes. **C'est la faille que cet Epic ferme.** | Constaté — prioritaire |
| E2-5 | Aucun envoi d'e-mail n'existe : le mot de passe oublié (capacité 2, Must) est la **première** fonction qui envoie un e-mail. L'envoi SMTP (ADR-006) sera donc posé ici, puis réutilisé par les notifications de l'epic-003. | Constaté |
| E2-6 | La production contient des demandes de test appartenant à l'étudiant émulé (le parcours joué par le capitaine le 2026-11-06). | Constaté — voir Q3 |
| E2-7 | Aucune maquette pour l'inscription ni le mot de passe oublié ; la maquette A.1 (connexion) existe et n'a **pas** de lien d'inscription, que le PRD exige (ADR-011, écarts connus). | Constaté |

## 3. Questions ouvertes, avec recommandation

| # | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Où le navigateur garde-t-il le jeton ? | **`localStorage`, envoyé en `Authorization: Bearer`.** Le frontend (Vercel) et l'API (Render) sont sur deux domaines : un cookie `httpOnly` exigerait `SameSite=None`, des réglages CORS avec identifiants et une protection CSRF, pour un gain limité. Le risque (vol du jeton par XSS) est réduit par React, qui échappe le texte, et par la durée de 8 h. À consigner en ADR. | **Décidé (2026-11-06)** |
| Q2 | Quel compte envoie les e-mails ? | ~~Un compte Gmail dédié au projet~~ | **Décidé autrement par le capitaine (2026-11-06)** : l'adresse **personnelle du capitaine** (`jeanguetcheencharles23@gmail.com`) envoie les e-mails, avec un **mot de passe d'application** Gmail (jamais son mot de passe) collé par lui dans Render (`SMTP_PASSWORD`). Conséquence : son adresse apparaît comme expéditeur des e-mails ; à remplacer par un compte dédié si l'application passe au service réel. |
| Q3 | Que deviennent les données du squelette en production ? | **Une migration supprime l'étudiant et l'agent émulés, leurs demandes et leur historique.** Ce sont des données de test, jamais de vraies demandes. Suppression définitive : à confirmer. | **Décidé (2026-11-06)** — suppression par migration dans US-009 |
| Q4 | À quoi ressemblent l'inscription et le mot de passe oublié, sans maquette ? | **Au même gabarit que la connexion (maquette A.1)** : panneau bleu à gauche, formulaire à droite. La connexion reçoit un lien « Créer un compte étudiant » et « Mot de passe oublié ? ». | **Décidé (2026-11-06)** |
| Q5 | Le blocage après 5 échecs s'applique-t-il par compte ou par adresse IP ? | **Par compte** (`SOLUTION_DESIGN.md` §7). Message identique pour un e-mail inconnu et un mauvais mot de passe, pour ne pas révéler quels comptes existent. | **Décidé (2026-11-06)** |
| Q6 | Faut-il vérifier l'adresse e-mail à l'inscription ? | **Non** : le PRD ne le demande pas ; la carte d'étudiant, vérifiée par l'agent, prouve l'identité (PRD §2). | **Décidé (2026-11-06)** |
| Q7 | Que voit le responsable avant le tableau de bord (epic-004) ? | **La file des demandes en lecture seule**, sans bouton d'action : le PRD §5 lui donne la lecture des demandes. Le tableau de bord la remplacera. | **Décidé (2026-11-06)** |
| Q8 | Que deviennent les mots de passe des comptes du personnel ? | Le script de l'administrateur du système **demande le mot de passe au clavier** (jamais en argument de commande, jamais dans un fichier) ; il sert aussi à le changer au départ d'un agent (PRD §9). | **Décidé (2026-11-06)** |

## 4. Lot de user stories, dans l'ordre de construction

| User story | Titre | Périmètre en une ligne | Dépend de |
|---|---|---|---|
| **US-006** | Inscription d'un étudiant | Migration `0003` (champs de sécurité) ; `POST /api/v1/auth/register` ; matricule et e-mail uniques ; mot de passe ≥ 8 haché bcrypt ; page « Créer un compte » | — |
| **US-007** | Connexion, déconnexion et blocage | `POST /api/v1/auth/login` → JWT 8 h ; 5 échecs → 15 min de blocage ; `GET /api/v1/auth/me` ; page de connexion d'après la maquette A.1 ; déconnexion ; redirection selon le rôle | US-006 |
| **US-008** | Comptes du personnel par l'administrateur du système | Script `python -m tools.manage_staff` : créer un agent ou un responsable, changer un mot de passe (saisi au clavier) | US-006 |
| **US-009** | Contrôle d'accès sur toutes les routes | 401 / 403 / 404 partout ; l'étudiant connecté remplace l'étudiant émulé, l'agent connecté l'agent émulé ; responsable en lecture seule ; frontend : routes protégées par rôle, plus de liens « (démo) » ; migration de suppression des émulés (Q3) | US-007, US-008 |
| **US-010** | Mot de passe oublié | Envoi SMTP (ADR-006) ; `POST /auth/forgot-password` (même réponse que l'e-mail existe ou non) et `POST /auth/reset-password` ; lien unique d'1 h, jeton haché ; pages correspondantes | US-007, compte Gmail (Q2) |

**Parallélisme** : US-008 peut se construire en même temps qu'US-007 (fichiers différents) ; US-010 aussi, une fois US-007 fusionnée, si le compte Gmail est prêt.

---

*epic-002-refinement.md — ouvert le 2026-11-06.*
