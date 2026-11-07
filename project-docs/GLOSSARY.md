---
created: 2026-09-08T17:38:40Z
updated: 2026-11-07T00:48:00Z
---

# GLOSSARY.md — FDS_ADMIN-UEH

**Répond à :** que veut dire ce terme ? — à consulter dès qu'un mot est ambigu, une fois rempli.
**Dépend de :** rien pour la section « Workstream, Epic et Milestone » (générique, déjà présente) ; de `PRD.md`, et surtout de `PLAN.md`, pour tout le reste.

> **Statut : V1 (2026-11-05).** Finalisé après `PLAN.md`, à partir de toutes les décisions prises dans les documents fondateurs.

---

## Acteurs et rôles

*Qui ou quoi interagit avec ce système, en une qualité distincte.*

> **Questions à se poser :**
> 1. Qui ou quoi touche ce système, et chacun a-t-il besoin de capacités, d'accès ou de niveaux de confiance différents ?
> 2. Y a-t-il un mot (comme « utilisateur » ou « agent ») qui pourrait désigner deux choses différentes selon le contexte, ici ? Faut-il le scinder en deux termes ?
> 3. Y a-t-il des modes ou des intentions distincts dans lesquels un même acteur peut se trouver, et qui méritent d'être nommés séparément ?

| Terme | Définition |
|---|---|
| **Étudiant** | Utilisateur qui crée lui-même son compte, soumet des demandes et les suit. Ne voit que ses propres demandes. |
| **Agent administratif** | Membre du personnel du secrétariat qui **traite** les demandes ; voit aussi le tableau de bord. Compte fourni. |
| **Responsable administratif** | Membre du personnel qui **supervise** (tableau de bord) et gère les types de documents. **Ne traite aucune demande.** Compte fourni. |
| **Personnel administratif** | Les agents administratifs et le responsable administratif, ensemble — tous ceux dont le compte est fourni. |
| **Administrateur du système** | La personne qui gère l'installation technique : crée les comptes du personnel, change leur mot de passe à leur départ, purge les données inutiles. **N'est pas un rôle de l'application** : il n'a aucun écran. |
| **Visiteur** | Personne non connectée : ne voit que la connexion et l'inscription. |
| **Système** | Auteur, dans l'historique, des changements automatiques : expiration, passage en Remise au téléchargement. |

**« Agent » a deux sens dans ce dépôt** : la personne du secrétariat, et l'assistant de code à qui s'adresse `AGENTS.md`. Règle : **« agent » seul désigne toujours l'agent administratif** (la personne) ; l'assistant de code s'écrit toujours **« agent IA »**. Dans le code, le rôle s'appelle `agent`.

---

## Composants du système

*Les pièces qui s'exécutent ou se déploient indépendamment.*

> **Questions à se poser :**
> 1. Quelles sont les pièces exécutables ou déployables indépendamment de ce système ?
> 2. Deux composants portent-ils des noms assez proches pour être confondus ? Qu'est-ce qui distingue chacun en une phrase ?
> 3. Y a-t-il un découpage naturel qui mérite d'être nommé comme catégorie (public contre privé, permanent contre à la demande) ?

- **Frontend** — l'application React, dossier `frontend/`, déployée sur Vercel.
- **API** (synonyme : **backend**) — l'application FastAPI, dossier `backend/`, déployée sur Render. Seule détentrice des règles métier.
- **Tâche quotidienne** — l'exécution planifiée GitHub Actions qui déclenche l'expiration. L'archivage, lui, se calcule à la lecture (epic-005, Q1).

---

## Magasins de données

*Où l'information persiste réellement.*

> **Questions à se poser :**
> 1. Où l'information persiste-t-elle réellement, et combien de magasins distincts y a-t-il ?
> 2. Un magasin détient-il plus d'une sorte de donnée qui mériterait d'être nommée séparément ?
> 3. Quel magasin, s'il était perdu, causerait le plus de dommages ?

- **Base de données** (PostgreSQL, Neon) — comptes, demandes, historique, types de documents, notifications. **La plus grave à perdre** : l'historique ne se reconstitue pas.
- **Stockage des fichiers** — cartes d'étudiant, pièces justificatives, documents finaux : depuis l'epic-003, une table de la même base PostgreSQL (`attachments`, ADR-014), jamais un dossier public.

---

## Vocabulaire du domaine

*Les termes de processus ou de contenu qu'une personne extérieure pourrait mal lire.*

> **Questions à se poser :**
> 1. Quels noms récurrents ou noms de processus une personne extérieure interpréterait-elle de travers sans définition ?
> 2. Quels termes reviennent sans arrêt dans les conversations sur ce projet sans être évidents à partir du mot seul ?
> 3. Y a-t-il un terme emprunté à un champ plus large qui signifie ici quelque chose de plus étroit ?

- **Année d'études** — l'année du cursus à laquelle se rapporte un relevé de notes. Liste fermée, dans cet ordre : MPC-I, MPC-II, EN-I, EN-II, EN-III, EM-I, EM-II, EM-III, GC-I, GC-II, GC-III, AR-I, AR-II, AR-III, LC-I, LC-II, LC-III, LC-IV, TOPO-I, TOPO-II. Le préfixe désigne la filière, le chiffre romain l'année dans cette filière.
- **Relevé de notes** — document qui porte les notes d'**une** année d'études ; la demande doit toujours préciser laquelle.
- **Matricule** — le code d'étudiant inscrit sur la carte d'étudiant. Saisi à l'inscription, unique ; l'agent administratif le compare à la carte jointe à la demande.
- **Certificat MPC-II** — le seul certificat délivré par la Faculté. « Certificat » sans autre précision désigne toujours celui-ci.

- **Demande** — une demande de document administratif faite par un étudiant ; l'objet central de l'application.
- **Numéro de ticket** — identifiant unique d'une demande, attribué à la soumission ; l'étudiant le présente au secrétariat. Format : **`FDS-` + les 2 premières lettres du prénom de l'étudiant, en majuscules et sans accent (« Étudiant » → `ET` ; un prénom d'une lettre est complété par `X`) + `-` + la date de soumission **à l'heure d'Haïti** (`America/Port-au-Prince`) au format `AAAAMMJJ` — une demande faite à 21 h le 5 novembre porte le 5, même s'il est déjà le 6 en UTC + `-` + un numéro séquentiel sur 3 chiffres**, par exemple `FDS-JO-20261105-001` pour Joas, le 5 novembre 2026. Le numéro séquentiel repart à `001` chaque jour et compte toutes les demandes du jour : il garantit l'unicité (deux demandes du même étudiant le même jour, ou deux prénoms commençant pareil, ne donnent jamais le même ticket).
- **Type de document** — ce qu'on peut demander (relevé de notes, attestation, Certificat MPC-II…). Liste gérée par le responsable administratif ; chaque type a son délai et indique si l'année d'études est requise.
- **Statut** — l'état courant d'une demande, parmi huit : **Soumise, Reçue, En traitement, Prête, Remise, Rejetée, Annulée, Expirée**. Les quatre derniers sont finaux.
- **Transition** — le passage d'un statut à un autre ; seules celles de la machine à états sont permises (`PRD.md` §6, `SOLUTION_DESIGN.md` §6).
- **Historique** — la liste datée de toutes les transitions d'une demande, avec leur auteur. **Ajout seul** : rien n'y est jamais modifié ni effacé.
- **Pièce justificative** — un fichier joint par l'étudiant à sa demande : PDF, JPG ou PNG, 4 Mo au maximum.
- **Carte d'étudiant** — pièce **obligatoire** de chaque demande ; prouve que le demandeur est étudiant de la FDS.
- **Document final** — le document demandé, déposé par l'agent administratif quand la demande est Prête, téléchargeable par l'étudiant.
- **Motif de rejet** — texte obligatoire saisi par l'agent administratif pour rejeter une demande ; visible par l'étudiant et envoyé par e-mail.
- **Remise** — statut final d'une demande dont l'étudiant a obtenu son document : retrait au secrétariat enregistré par l'agent administratif, ou premier téléchargement.
- **Expiration** — passage automatique en Expirée d'une demande restée **Soumise** au-delà du délai de son type de document.
- **Délai** — nombre de jours avant l'expiration, fixé par type de document ; 8 par défaut.
- **Archivage** — retrait automatique des listes courantes des demandes clôturées depuis plus de 6 mois ; elles restent consultables dans « Archives ».
- **Purge** — suppression **manuelle** des données inutiles par l'administrateur du système. À ne pas confondre avec l'archivage, qui ne supprime rien.

---

## Workstream, Epic et Milestone

*Générique — à réutiliser tel quel.*

- **Workstream** = *quel domaine fonctionnel*. Ne se termine jamais. Peut être revisité par un Epic ultérieur. Identifiant : `WS-NN` (deux chiffres).
- **Epic** = *quand, et quelle quantité à la fois*. Étape de construction séquentielle et bornée dans le temps. Identifiant : `epic-NNN-name` (dossier à trois chiffres).
- **Milestone** = *ce qui est livré*. La représentation GitHub d'un Epic — et non un quatrième concept distinct.

> **Question à se poser :** ce projet a-t-il véritablement besoin des trois axes, ou est-il assez petit pour que deux d'entre eux se confondent en un seul ? Quels sont les Workstreams réels de ce projet, indépendamment de l'ordre dans lequel ils seront construits ?

**Ici, les trois axes servent** : 7 Workstreams (WS-00 à WS-06, `SOLUTION_DESIGN.md` §2) répartis en 5 Epics (`PLAN.md`), un Epic correspondant à un Milestone GitHub. Un même Workstream traverse plusieurs Epics (WS-03 est touché par les Epics 001, 003, 004 et 005).

---

## Documents du projet

*Générique — simple renvoi.*

Le document canonique listant tous les autres documents du projet : `AGENTS.md` (voir aussi `PRD.md` §14).

---

*GLOSSARY.md — FDS_ADMIN-UEH — V1.*
