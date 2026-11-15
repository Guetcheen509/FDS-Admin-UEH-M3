---
created: 2026-09-08T17:38:40Z
updated: 2026-11-15T13:22:36Z
---

# SOLUTION_DESIGN.md — FDS_ADMIN-UEH

**Répond à :** comment est-ce construit ? En quels Workstreams cela se décompose-t-il ?
**Dépend de :** `PRD.md` + `NFR.md`.

> **Statut : V1 (2026-11-05).** Rédigé à partir des réponses de l'équipe et du cahier des charges du Projet 1 (§9 à §11).

**En bref** : une application web en trois tiers — un frontend React, **une seule** API FastAPI (monolithe modulaire), une base PostgreSQL et un stockage de fichiers. Contraintes dures fixées par le cours : quatre couches côté backend, Feature-Sliced Design côté frontend, frontend sur Vercel, API sur Render / Railway / Fly, PostgreSQL managé.

---

## 1. Objet et périmètre

> 1. De quoi ce document est-il responsable de décider, qu'aucun autre document ne décide ?
> 2. Qu'est-ce qui est explicitement en dehors de l'autorité de ce document (par exemple, les décisions produit appartiennent au PRD) ?

Ce document décide **comment** FDS Admin est construit : découpage en Workstreams, architecture, pile technique, données, authentification, déploiement, et les ADR qui justifient chaque choix.

Il ne décide pas **quoi** construire ni pour qui (`PRD.md`), **quel niveau de qualité** atteindre (`NFR.md`), ni **dans quel ordre** construire (`PLAN.md`).

## 2. Workstreams — définition canonique de `WS-NN`

> **Rappel de vocabulaire (générique, indépendant du produit — voir aussi `GLOSSARY.md` § Workstream, Epic et Milestone) :**
> - **Workstream** = *quel domaine fonctionnel*. Ne se termine jamais, peut être revisité par un Epic ultérieur. Identifiant : `WS-NN` (deux chiffres).
> - **Epic** = *quand, et quelle quantité à la fois*. Étape de construction séquentielle et bornée dans le temps. Identifiant : `epic-NNN-name`.
> - **Milestone** = *ce qui est livré*. La représentation native GitHub d'un Epic, et non un concept distinct.
>
> Les Workstreams se définissent ici ; les Epics (qui regroupent des Workstreams dans le temps) se définissent ensuite, dans `PLAN.md`.

> 1. Quels sont les domaines fonctionnels indépendants de ce système, indépendamment de l'ordre de construction ?
> 2. Deux Workstreams pourraient-ils être travaillés par des personnes différentes en même temps sans se gêner ?
> 3. Y a-t-il un Workstream caché à l'intérieur d'un autre qui mériterait son propre identifiant ?

| ID | Workstream | Ce qu'il couvre (capacités du PRD §6) |
|---|---|---|
| **WS-00** | Socle technique | Structure du dépôt, contrôles d'architecture (`test_architecture.py`, Steiger), configuration, déploiement, tâche planifiée |
| **WS-01** | Comptes et accès | Inscription, connexion, mot de passe oublié, rôles, blocage après échecs — capacités 1, 2 |
| **WS-02** | Dépôt des demandes | Soumission, carte d'étudiant, pièces, numéro de ticket, année du relevé, modification et annulation tant que Soumise, historique de l'étudiant — capacités 3 à 7 |
| **WS-03** | Traitement et cycle de vie | Machine à états, rejet avec motif, remise, expiration, dépôt et téléchargement du document final, archivage — capacités 8 à 10, 15, 16, 21 |
| **WS-04** | Notifications | E-mails de base et e-mails enrichis — capacités 11, 12 |
| **WS-05** | Pilotage | Tableau de bord, filtres et recherche, statistiques et rapports, gestion des types de documents et de leurs délais — capacités 13, 14, 17, 18 |
| **WS-06** | Échanges et satisfaction | Messages sur une demande, évaluation de satisfaction — capacités 19, 20 |

**Travail en parallèle** : une fois WS-01 et WS-02 en place, WS-04, WS-05 et WS-06 peuvent avancer en même temps, par des personnes différentes : ils lisent les demandes sans modifier les règles de WS-03.

**Le Workstream caché** était WS-00 : le socle (dépôt, contrôles, déploiement) n'appartient à aucun domaine fonctionnel mais conditionne tous les autres.

## 3. Vue d'ensemble du système

> 1. En quelques phrases, comment les pièces principales s'articulent-elles de bout en bout ?
> 2. Quel est le diagramme ou le flux unique qui expliquerait cela le plus vite à un nouvel ingénieur ?

Trois tiers, une seule règle : **toute la logique métier vit dans l'API**.

```text
Navigateur (React, Vercel)  --HTTPS / JSON-->  API FastAPI (Render)  --->  PostgreSQL (Neon)
   affiche et saisit                            règles métier,       --->  Fichiers (dans PostgreSQL, ADR-014)
   aucune règle métier                          contrôle d'accès     --->  Envoi d'e-mails (SMTP)
                                                        ^
                                  GitHub Actions (tâche quotidienne : expiration, archivage)
```

Le flux qui explique tout : l'étudiant soumet → l'API vérifie, crée la demande (Soumise), enregistre l'historique, stocke les fichiers, envoie l'e-mail → l'agent fait avancer le statut, chaque transition étant contrôlée par la machine à états de la BLL → l'étudiant lit le statut et l'historique.

Le diagramme de composants est la figure 7 du cahier des charges (`exploration/cahier-des-charges-projet1/images/image-07.png`).

## 4. Carte des composants

> 1. Quels sont les composants réellement exécutables ou déployables, et qu'est-ce que chacun possède ?
> 2. Quels ports, quelles URL, quels points d'entrée chacun expose-t-il ?
> 3. Y a-t-il ici un composant qui est en réalité deux composants déguisés en un seul ?

| Composant | Hébergement | Ce qu'il possède | Point d'entrée |
|---|---|---|---|
| `frontend/` | Vercel | Les écrans des trois rôles, en React + Vite, organisés en FSD | URL publique Vercel |
| `backend/` | Render | Toutes les règles métier et le contrôle d'accès, en quatre couches | `https://<api>/api/v1/…` ; documentation OpenAPI désactivée en production |
| Base de données | Neon (PostgreSQL) | Comptes, demandes, historique, types de documents, notifications | Chaîne de connexion en variable d'environnement |
| Stockage des fichiers | **PostgreSQL (Neon)**, table `attachments` (ADR-014) | Cartes d'étudiant, pièces, documents finaux | Uniquement via l'API, jamais directement par le navigateur |
| Envoi d'e-mails | **API Brevo (HTTPS)**, expéditeur : l'adresse Gmail du capitaine, vérifiée dans Brevo ; SMTP Gmail en repli hors de Render (ADR-013) | Notifications, mot de passe oublié | Uniquement via l'API (`dal/dal_email.py`) |
| Tâche quotidienne | **GitHub Actions** (planification) | Déclenchement de l'expiration et de l'archivage | Appelle une route protégée de l'API |

**Le composant déguisé : la tâche planifiée.** L'expiration (PRD §6, capacité 15) et l'archivage (capacité 21) doivent se produire même si personne n'utilise l'application — or l'API gratuite se met en veille et ne peut pas planifier de tâche. D'où deux mécanismes complémentaires :
- **à chaque lecture**, l'API passe d'abord en Expirée les demandes dont le délai est dépassé — l'affichage est donc toujours juste ;
- **une fois par jour**, GitHub Actions appelle une route protégée par une clé secrète, qui rattrape les demandes que personne n'a consultées et déclenche leurs e-mails.

**Organisation interne** : les deux moitiés suivent `project-docs/_ARCHITECTURE_EXPLAINED.md`, adopté tel quel — quatre couches `entities / dal / bll / api` (+ `core/`) côté backend, couches FSD `app / pages / widgets / features / entities / shared` côté frontend (ADR-002).

**Avant de répondre à cette section, lisez `project-docs/_ARCHITECTURE_EXPLAINED.md`.** Il propose une structure interne établie pour les deux moitiés d'un projet — un backend en couches (entities / dal / bll / api, avec des DTO et le versionnage à la frontière) et un frontend en Feature-Sliced Design — accompagnée des conventions de nommage et d'une pile technique recommandée, chacune avec son raisonnement et son coût énoncés.

**Traitez-le comme une proposition à accepter ou à remplacer délibérément, non comme un défaut à appliquer en silence.** Un service utilitaire à un seul point d'entrée n'a pas besoin de quatre couches, et le forcer à les adopter est une erreur à part entière. Quoi que vous décidiez, **consignez la décision ici** — c'est à cela que sert cette section, et « nous avons pris celle du kit » est une réponse parfaitement valable du moment qu'elle est écrite.

`project-docs/learnings/03-backend-layered-architecture-template.md` porte le raisonnement long de ce motif backend, y compris le compromis à faire quand deux services ont besoin de la même table.

## 5. Pile technique

> 1. Quelle est la pile pour chaque partie majeure du système, et pourquoi ce choix précisément ?
> 2. Y a-t-il une pièce de la pile qui est un espace réservé ou une supposition plutôt qu'une vraie décision à ce stade ?

| Partie | Technologie | Pourquoi |
|---|---|---|
| Frontend | React + Vite + TypeScript, TailwindCSS, **Node 24** | Écosystème mature, cohérent avec les maquettes ; FSD (ADR-002). Node 24 partout (poste, CI, Vercel) : le fichier de verrouillage de npm 11 est refusé par npm 10 (`reviews/01` F1) |
| Frontend — routage et données | React Router, TanStack Query, Zustand | Pile du kit (`_ARCHITECTURE_EXPLAINED.md`) : cache des requêtes, état partagé minimal |
| Frontend — contrôles | Steiger (architecture FSD), Vitest | Exigés par le cours (`npx steiger src`, `npm test`) |
| Backend | **Python 3.11** + FastAPI (Uvicorn) | Validation et documentation OpenAPI intégrées ; laisse libre l'organisation en couches (ADR-004) |
| Validation | Pydantic | Entrées et sorties typées ; 422 automatique |
| Base de données | PostgreSQL (Neon) | Relationnelle, transactionnelle, contraintes FK et CHECK |
| ORM et migrations | SQLAlchemy 2 + Alembic | Requêtes paramétrées ; migrations versionnées ; SQLAlchemy confiné à la DAL |
| Authentification | JWT (8 h) + bcrypt | Sans état, suffisant pour trois rôles (NFR § Sécurité) |
| Fichiers | PostgreSQL (Neon), colonne binaire, derrière une seule classe de la DAL | Le disque de l'API n'est pas persistant ; aucun compte de plus ; volume tenu par la suppression à chaque statut final (ADR-014, ADR-010) |
| E-mails | API transactionnelle Brevo (HTTPS), envoi en tâche d'arrière-plan | Gratuit (300 par jour) ; Render bloque SMTP sur son offre gratuite ; l'utilisateur n'attend pas l'envoi (ADR-013) |
| Tâche planifiée | GitHub Actions (cron quotidien) | L'API gratuite se met en veille et ne planifie rien (ADR-007) |
| Tests backend | pytest, client de test FastAPI, coverage.py + radon (score CRAP) | Tests de la BLL sans serveur ; CRAP exigé par le cours |

**Supposition qui s'est révélée fausse** : SMTP Gmail depuis Render — l'offre gratuite bloque les ports SMTP (`reviews/02-epic-002-comptes-review.md` F1). Remplacé par l'API Brevo (ADR-013) ; changer encore de fournisseur ne toucherait que `dal/dal_email.py`.

## 6. Couche de données

> 1. Où vit réellement chaque sorte de donnée, et sous quelle forme ?
> 2. Quel magasin est la source de vérité si deux magasins pouvaient se contredire ?
> 3. Quel est le schéma ou le contrat, assez précisément pour que deux implémentations ne dérivent pas ?

Le modèle part des 7 entités du cahier des charges (§9.1), adaptées aux décisions du PRD.

| Entité | Attributs principaux | Relations |
|---|---|---|
| **Utilisateur** | nom, prénom, e-mail (unique), **matricule** (unique, étudiants seulement — le code d'étudiant inscrit sur la carte), mot de passe haché, **rôle** (`etudiant` / `agent` / `responsable`), nombre d'échecs de connexion, bloqué jusqu'à, jeton de réinitialisation (haché) et son expiration | Dépose 0..* demandes (étudiant) ; traite 0..* demandes (agent) |
| **TypeDocument** | libellé, **délai d'expiration en jours** (8 par défaut), **année requise** (vrai pour le relevé de notes), actif | Qualifie 0..* demandes |
| **Demande** | numéro de ticket (unique), date de soumission, **statut**, **année d'études** (obligatoire si le type l'exige), motif de rejet, date d'expiration prévue, archivée | 1 étudiant, 1 type, 0..1 agent ; possède historique, pièces, document final, notifications, messages, évaluation |
| **HistoriqueStatut** | ancien statut, nouveau statut, date et heure, auteur (utilisateur ou « système ») | Appartient à 1 demande — **ajout seul** |
| **Piece** | nature (`carte` / `justificatif` / `document_final`), nom d'origine, clé de stockage, type, taille, date d'ajout, **date de suppression** | Appartient à 1 demande. Quand la demande atteint un statut final (Remise, Rejetée, Annulée, Expirée), les fichiers `carte` et `justificatif` sont supprimés du stockage ; la ligne reste, avec sa date de suppression (ADR-010) |
| **Notification** | type d'événement, date d'envoi, succès ou échec | Appartient à 1 demande |
| **Message** *(Could)* | auteur, texte, date | Appartient à 1 demande |
| **Evaluation** *(Could)* | note, commentaire, date | 0..1 par demande |

**Statuts** (contrainte CHECK en base, doublée par la machine à états de la BLL) : `soumise`, `recue`, `en_traitement`, `prete`, `remise`, `rejetee`, `annulee`, `expiree`.

**Année d'études** : liste fermée de `GLOSSARY.md`, contrainte en base.

**Sources de vérité** : celles du cahier des charges (§9.2) — `Demande.statut` pour l'état courant, `HistoriqueStatut` pour la trace, `Utilisateur` pour l'identité et les rôles, le stockage de fichiers pour le contenu binaire (la base ne garde que la clé), `TypeDocument` pour les types et leurs délais.

**Noms dans le code** (epic-001) : les tables portent des noms anglais, comme tout identifiant de code — `users` (Utilisateur), `document_types` (TypeDocument), `requests` (Demande), `status_history` (HistoriqueStatut) ; les entités ci-dessus restent le vocabulaire du domaine. Schéma réel : `backend/app/dal/dal_tables.py` et les migrations `backend/alembic/versions/`.

**Écarts avec le cahier des charges** : une seule table `Utilisateur` avec un rôle, au lieu de `Etudiant` + `PersonnelAdministratif` (ADR-008) ; la carte d'étudiant et le document final sont des `Piece` d'une nature particulière, pas des tables à part.

## 7. Flux d'authentification et d'autorisation *(Conditionnelle — à sauter s'il n'y a aucun contrôle d'accès)*

> 1. Étape par étape, comment passe-t-on d'anonyme à authentifié, puis à autorisé pour une action précise ?
> 2. Qu'est-ce qui est émis (un jeton, une session, une clé), et que prouve-t-il réellement ?

**Applicable.**
1. L'utilisateur envoie son e-mail et son mot de passe.
2. L'API vérifie que le compte n'est pas bloqué, compare le mot de passe au hachage bcrypt ; après 5 échecs, le compte est bloqué 15 minutes.
3. En cas de succès, l'API émet un **JWT signé (HS256), valable 8 heures**, qui contient l'identifiant et le rôle — rien d'autre.
4. À chaque requête, l'API vérifie dans cet ordre : **le jeton** (sinon 401), **le rôle** (sinon 403), puis **la propriété** — par exemple, cette demande appartient-elle à cet étudiant (sinon 404, pour ne pas révéler qu'elle existe).

**Ce que prouve le jeton** : que son porteur s'est authentifié il y a moins de 8 heures avec ce rôle. Il ne prouve pas qu'il est étudiant de la FDS : c'est la carte, vérifiée par l'agent, qui le prouve (PRD §2).

**Mot de passe oublié** : un lien à usage unique, valable 1 heure, est envoyé par e-mail ; le jeton est stocké haché.

**Tâche quotidienne** : elle s'authentifie par une clé secrète dédiée, en variable d'environnement, valable uniquement pour sa route.

## 8. Architecture temps réel ou interactive *(Conditionnelle — à sauter si rien n'est en direct ni en flux)*

> 1. Qu'est-ce qui doit se passer en temps réel, par rapport à ce qui peut rester en requête/réponse ?
> 2. Quel est le repli si le canal temps réel tombe au milieu d'une interaction ?

**Non applicable.** Rien n'exige le temps réel : le suivi des statuts et les messages (Could) se rafraîchissent en interrogeant l'API à intervalle régulier (toutes les 30 secondes sur un écran ouvert).

## 9-10. Boucle de mise à jour ou de retour automatisée *(Conditionnelle — à sauter si le contenu et le comportement ne changent que par édition manuelle)*

> 1. Quelque chose dans ce système se met-il à jour tout seul en fonction de l'usage ou de nouvelles données ? Qu'est-ce qui le déclenche ?
> 2. Qui relit un changement automatisé avant sa mise en service, si quelqu'un le fait ?
> 3. Quelle est la pire chose qu'une boucle de mise à jour automatisée pourrait faire si on la laissait sans contrôle ?

**Non applicable.** L'expiration et l'archivage sont automatiques mais suivent des règles fixes (PRD §6) ; rien n'apprend ni ne se modifie en fonction de l'usage.

## 11. Vue d'ensemble du déploiement

> 1. Où ceci tourne-t-il réellement aujourd'hui, et où tournera-t-il au lancement ?
> 2. Quel est le chemin entre un changement local et sa mise en service ?
> 3. Y a-t-il une étape de CI/CD, et qu'est-ce qu'elle conditionne réellement ?

| Composant | Où | Mise en service |
|---|---|---|
| `frontend/` | Vercel | Production : déploiement automatique à chaque fusion sur `main`. **Aperçu** : un déploiement de prévisualisation par Pull Request, avec son URL commentée sur la PR |
| `backend/` | Render | Déploiement automatique à chaque fusion sur `main`, **seulement une fois la CI passée** (réglage Render « After CI checks pass ») ; migrations Alembic appliquées au démarrage |
| Base | Neon | Managée |
| Fichiers | Neon (table `attachments`) | Managé, avec la base |
| Tâche quotidienne | GitHub Actions | Planification dans `.github/workflows/` |
| **Environnement supplémentaire** : base, API et site en conteneurs Docker | VM `devops2` du serveur Proxmox de la Fac (ADR-015, US-028) | Pipeline `cd-vm.yml`, déclenché quand la CI de `main` est verte : publication des images sur ghcr.io, puis job `deploy-vm` exécuté **sur la VM** par un runner GitHub auto-hébergé. Site `http://192.168.20.17:8081`, joignable depuis le réseau de la Fac |

**Du poste local à la production** : branche par user story → Pull Request → la CI passe → fusion sur `main` → déploiement automatique.

**Décidé (2026-11-05) — déployer en continu pendant qu'on code (CI/CD).** La chaîne de déploiement est posée **dès la fin d'US-001**, avant tout code métier : chaque story est ensuite en ligne dès sa fusion, et chaque Pull Request a son aperçu Vercel pour être relue dans le navigateur. Le déploiement passe par les intégrations Git natives de Vercel et Render (pas de jeton de déploiement à gérer dans GitHub Actions) ; la protection de `main` (CI obligatoire) garantit que seul du code vérifié est déployé. L'aperçu par PR ne concerne que le frontend : il appelle l'API de production, les environnements d'aperçu de Render étant payants.

**CI (GitHub Actions, `.github/workflows/ci.yml`)** sur chaque Pull Request et chaque push sur `main` : job `backend` — `pytest` (dont `tests/unit/test_architecture.py`) sous couverture, puis le score CRAP, bloquant à 30 ; job `frontend` — `npx steiger ./src`, `npm test`, `npm run lint`, `npm run build` ; puis job `images` — construction des trois images Docker, sans publication. Le déploiement sur la VM de la Fac est un pipeline séparé, `cd-vm.yml`, qui démarre après la CI de `main` (ADR-015). **Une Pull Request dont un contrôle échoue, ou qui n'est pas à jour avec `main`, ne peut pas être fusionnée** (protection de `main`), et Render ne déploie qu'une fois la CI de `main` passée. Détail : `technical-specs/ws-tech-00-socle-technique.md`.

**Développement local** *(décidé le 2026-11-05)* : pas de Docker ; la base locale est la branche `dev` du projet Neon, la production sa branche principale. Seuls Python et Node sont à installer. **Complété le 2026-11-15 (US-028)** : `docker-compose.yml` à la racine lance aussi base, API et site en conteneurs, pour qui a Docker ; il reste facultatif.

**Secrets** : uniquement dans les variables d'environnement de Vercel, Render et GitHub, et dans le fichier `~/fds-admin/.env` de la VM de la Fac (`chmod 600`) ; jamais dans le dépôt (`.env` ignoré).

## 12. Hypothèses

> 1. Qu'est-ce que cette conception suppose vrai sans que cela ait été réellement vérifié ?
> 2. Quelle hypothèse, si elle était fausse, imposerait une refonte plutôt qu'un correctif ?

**Supposé sans avoir été vérifié :**
- ~~SMTP Gmail accepte nos envois~~ — **faux depuis Render** (`reviews/02` F1) ; Brevo accepte nos envois et les e-mails n'arrivent pas en spam (un expéditeur `@gmail.com` envoyé par Brevo peut y tomber) ;
- les 0,5 Go de l'offre gratuite de Neon tiennent, fichiers compris, grâce à la suppression des pièces à chaque statut final (ADR-010, ADR-014) ;
- une exécution par jour de la tâche planifiée suffit pour l'expiration ;
- les agents utilisent réellement l'application (PRD §3).

**Aucune ne force une refonte** : l'e-mail et le stockage sont chacun derrière une seule implémentation, remplaçable ; la fréquence de la tâche se change dans un fichier. La plus coûteuse — des agents qui n'adoptent pas l'outil — est un risque produit, pas d'architecture.

## 13. Hors périmètre

> 1. Qu'est-ce qui est architecturalement exclu de cette version, et pourquoi ?
> 2. Y a-t-il ici une exclusion qu'un Workstream ultérieur devra revisiter ?

- **Pas de microservices** — une seule API (ADR-001).
- **Pas de temps réel** (WebSocket) — interrogation périodique (§8).
- **Pas de cache applicatif** — le volume ne le justifie pas (NFR § Performance).
- **Pas d'application mobile native** — application web utilisable sur téléphone (PRD §13).

**À revisiter** : le temps réel, par WS-06, si les messages entre étudiant et agent deviennent très utilisés.

## 14. Registres de décision d'architecture (ADR)

*Générique — réutilisez le tableau tel quel. Les entrées ne sont jamais supprimées, seulement marquées `Dépréciée` avec une date et une raison.*

| # | Décision | Alternative rejetée | Raison | Statut |
|---|---|---|---|---|
| ADR-001 | Monolithe modulaire : une seule API, découpée en modules métier | Microservices | Volume faible, équipe de trois, un seul déploiement à maintenir (cahier des charges §11.6) | Acceptée |
| ADR-002 | Quatre couches côté backend (entities / dal / bll / api), Feature-Sliced Design côté frontend | Organisation libre, ou un seul dossier `components/` | Exigé par le cours ; sens des dépendances vérifié automatiquement (cahier des charges §11.6) | Acceptée |
| ADR-003 | API REST en JSON | GraphQL | Ressources et transitions d'état simples ; trois rôles aux vues bien définies (cahier des charges §11.6) | Acceptée |
| ADR-004 | FastAPI | Django, Flask | Validation et OpenAPI intégrées ; laisse libre l'organisation en couches (cahier des charges §11.6) | Acceptée |
| ADR-005 | Fichiers dans Supabase Storage, compartiment privé, servis uniquement par l'API | Disque du serveur de l'API | Le disque des offres gratuites n'est pas persistant ; un fichier ne doit jamais être public | **Dépréciée (2026-11-06)** : remplacée par ADR-014 |
| ADR-006 | E-mails par SMTP Gmail, compte dédié | Service transactionnel (Resend) | Gratuit et simple ; Resend reste le repli si les e-mails tombent en spam | **Dépréciée (2026-11-06)** : Render bloque SMTP sur son offre gratuite ; remplacée par ADR-013 |
| ADR-007 | Expiration vérifiée à chaque lecture **et** tâche quotidienne GitHub Actions | Tâche planifiée dans l'API | L'API gratuite se met en veille et ne peut rien planifier ; la vérification à la lecture garantit un affichage juste, la tâche quotidienne déclenche les e-mails | Acceptée |
| ADR-008 | Une seule table `Utilisateur` avec un rôle | Deux tables `Etudiant` et `PersonnelAdministratif` (cahier des charges) | Une seule connexion, un seul auteur possible dans l'historique, contrôle des rôles uniforme | Acceptée |
| ADR-010 | Suppression des fichiers `carte` et `justificatif` dès l'entrée dans un statut final (Remise, Rejetée, Annulée, Expirée), dans la même opération BLL que la transition ; la ligne `Piece` est conservée avec une date de suppression | Conserver les fichiers jusqu'à l'archivage ou la purge | Données personnelles inutiles une fois le document obtenu (minimisation RGPD) ; libère le stockage (NFR § Montée en charge). Si la suppression du fichier échoue, la transition est quand même enregistrée et l'échec est journalisé pour une nouvelle tentative | Acceptée |
| ADR-009 | Un jeton JWT unique, valable 8 heures | Jeton de 15 minutes + jeton de renouvellement de 7 jours avec rotation (cahier des charges) | Moins de code à écrire et à tester avant le rendu ; risque accepté (NFR § Sécurité) | Acceptée |
| ADR-011 | Les écrans du frontend suivent les **maquettes de l'Annexe A du cahier des charges** (`exploration/cahier-des-charges-projet1/images/image-08.png` à `image-12.png`) : charte bleue, panneau latéral bleu nuit avec le logo « FA », contenu sur fond clair, libellés en capitales au-dessus des champs, bouton principal bleu. **Quand une maquette contredit une décision du PRD, le PRD l'emporte** ; écarts connus : bouton de téléchargement du document final présent (Should, PRD §6), fichiers PNG acceptés, délai de 8 jours par défaut affiché depuis le type de document, seule la carte d'étudiant est obligatoire (pas de pièce d'identité), lien d'inscription sur l'écran de connexion, numéro de ticket au format du `GLOSSARY.md` (et non `FDS-2026-0341`), Certificat MPC-II comme seul certificat. **Ajout de l'équipe (2026-11-05)** : une photo du campus (`frontend/public/images/campus-fds.webp`) sert d'**image de fond à toutes les pages**, sous un voile bleu nuit de la charte ; le contenu reste sur des cartes blanches opaques pour garder le contraste de 4,5:1 | Concevoir les écrans librement | Décision de l'équipe (2026-11-05) : les maquettes ont été validées au Projet 1 et donnent une interface cohérente sans débat de design ; elles respectent déjà les contrastes WCAG 2.2 AA | Acceptée |
| ADR-012 | Le jeton JWT est gardé dans le `localStorage` du navigateur et envoyé dans l'en-tête `Authorization: Bearer` | Cookie `httpOnly` | Frontend (Vercel) et API (Render) sont sur deux domaines : un cookie exigerait `SameSite=None`, CORS avec identifiants et une protection CSRF. Risque accepté : un script injecté (XSS) pourrait lire le jeton ; réduit par React, qui échappe le texte, et par la durée de 8 h (`epic-002-refinement.md` Q1) | Acceptée |
| ADR-013 | E-mails par l'**API transactionnelle de Brevo**, en HTTPS ; expéditeur : l'adresse Gmail du capitaine (vérifiée dans Brevo), clé `BREVO_API_KEY` dans Render ; SMTP Gmail gardé en repli hors de Render | SMTP Gmail depuis Render (ADR-006) ; Resend | Render bloque les ports SMTP sur son offre gratuite (`reviews/02` F1). Brevo : gratuit, 300 e-mails par jour, permet un expéditeur `@gmail.com` vérifié par simple code, alors que Resend exige un nom de domaine à soi pour écrire à d'autres que le titulaire du compte | Acceptée |
| ADR-014 | Carte, pièces et documents finaux stockés **dans PostgreSQL (Neon)**, table `attachments` (contenu binaire), servis uniquement par l'API après contrôle d'accès ; une seule classe de la DAL les lit et les écrit | Supabase Storage (ADR-005) | Décision du capitaine (2026-11-06, `epic-003-refinement.md` Q1) : aucun compte ni clé de plus à la veille du dépôt. Volume : 30 demandes par mois × 5 fichiers × 4 Mo au pire, ramené à presque rien par la suppression à tout statut final (ADR-010) ; l'offre gratuite de Neon donne 0,5 Go. Passer à Supabase ne changerait que cette classe | Acceptée |
| ADR-015 | **Environnement supplémentaire sur la VM Proxmox de la Fac**, en conteneurs Docker (base PostgreSQL comprise), déployé par le pipeline `cd-vm.yml`, enchaîné après la CI de `main` : images construites sur GitHub et publiées sur ghcr.io (privé, étiquetées par SHA), puis téléchargées et lancées par un **runner GitHub auto-hébergé sur la VM** (étiquette `proxmox`). Render, Vercel et Neon restent la production | Connexion SSH depuis GitHub ; construire les images sur la VM | Le réseau de la Fac bloque les connexions entrantes, alors que la VM joint GitHub : le runner appelle GitHub, aucun port n'est ouvert. Construire sur GitHub garde la VM (partagée, 8 Go) légère et permet un retour arrière par SHA (`rollback.yml`). **Séparé de la CI** parce que Render (« After CI checks pass ») ne déploie que si **tous** les contrôles du commit réussissent : le CD de la VM démarre après la CI et un échec sur la VM n'y produit qu'un avertissement, jamais un contrôle rouge — Render et Vercel ne dépendent pas de la VM (US-028) | Acceptée |

> **Questions à se poser, pour chaque nouvelle entrée :**
> 1. Qu'a-t-on décidé qui aurait plausiblement pu aller dans l'autre sens ?
> 2. Pourquoi l'autre option a-t-elle été rejetée, assez précisément pour que personne ne la repropose sans le savoir ?

## 15. Questions ouvertes

> 1. Qu'est-ce qui est véritablement non résolu à l'instant, sans bloquer le démarrage, mais sans être oublié non plus ?
> 2. Qui ou quoi résoudrait chaque question ouverte, et quand ?

| Question | Qui la tranche | Quand |
|---|---|---|
| Quelles données exactement la purge manuelle peut-elle effacer, et à quelle fréquence ? (NFR § Montée en charge) | L'équipe | Avant la fin de l'Epic qui livre l'archivage |

---

*SOLUTION_DESIGN.md — FDS_ADMIN-UEH — V1.*
