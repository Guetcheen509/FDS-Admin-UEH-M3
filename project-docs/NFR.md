---
created: 2026-09-08T17:38:40Z
updated: 2026-11-05T18:26:52Z
---

# NFR.md — FDS_ADMIN-UEH

**Répond à :** quel niveau de qualité ce produit doit-il atteindre ?
**Dépend de :** `PRD.md` (document compagnon, et non un sous-ensemble de celui-ci).

> **Statut : V1 (2026-11-05).** Rempli à partir des réponses de l'équipe et du cahier des charges du Projet 1 (§11). Les points « à confirmer » ont été tranchés par l'équipe le 2026-11-05.
>
> **Note sur le sigle.** `NFR` veut dire *Non-Functional Requirements* — les exigences non fonctionnelles. Le nom du fichier reste en anglais, comme tous les chemins de ce kit.

---

## Performance

> 1. Quel temps de réponse donnerait à un utilisateur réel l'impression que c'est cassé ?
> 2. Y a-t-il un moment de charge de pointe connu ?
> 3. Que mesure-t-on réellement — le temps de chargement d'une page, la latence d'une API, autre chose ?

| Mesure | Cible |
|---|---|
| Latence de l'API (95e centile) | **< 500 ms** |
| Affichage d'une page sur téléphone en 4G | **< 3 s** |
| Soumission d'une demande avec pièces (4 Mo max par fichier) | **< 10 s** |

**Pics de charge** : aucun. La Faculté reçoit peu de demandes par jour (§ Montée en charge) ; aucune période ne crée de charge notable.

**Moyens** (cahier des charges §11.3) : pagination des listes (20 par défaut, 100 au maximum), statistiques calculées en SQL agrégé, chargement des relations maîtrisé (pas de N+1), e-mails envoyés en arrière-plan, index sur les colonnes consultées. Pas de cache applicatif en V1.

## Fiabilité et disponibilité

> 1. Que signifie « en panne » pour ce produit, précisément ?
> 2. Une indisponibilité est-elle acceptable, et quand ?
> 3. Quel est le plan si une dépendance dont ceci dépend tombe ?

**« En panne » veut dire** : l'étudiant ne peut plus se connecter, soumettre une demande ou voir son statut — ou l'agent ne peut plus changer un statut.

**Indisponibilité acceptée en V1** *(confirmé par l'équipe, 2026-11-05)* : l'offre gratuite de l'hébergeur de l'API met le service en veille après 15 minutes sans activité ; la première requête suivante prend 30 à 60 s. C'est accepté pour un projet de cours, à deux conditions : l'interface affiche un message d'attente plutôt qu'une erreur, et l'API est réveillée avant chaque démonstration.

**Si une dépendance tombe :**
| Dépendance | Effet | Ce que fait l'application |
|---|---|---|
| Service d'envoi d'e-mails | Notifications non reçues | Le changement de statut est **quand même enregistré** ; l'échec d'envoi est journalisé |
| Base de données | Application inutilisable | Message clair à l'utilisateur, sans détail technique |
| Stockage des fichiers | Soumission et téléchargement impossibles | Message clair ; aucune demande n'est enregistrée à moitié (transaction annulée) |

## Capacité de montée en charge

> 1. Que se passe-t-il si l'usage est multiplié par dix du jour au lendemain ?
> 2. Quelle ressource s'épuise la première ?
> 3. La montée en charge est-elle ici un risque réel à court terme, ou une hypothèse pour la V1 ?

**Volume réel** : environ **400 étudiants** à la Faculté des Sciences, et **jusqu'à 30 demandes par mois**. Multiplié par dix, cela fait 300 demandes par mois — une dizaine par jour : aucune ressource de calcul n'est menacée.

**La ressource qui s'épuise la première : le stockage des fichiers.** Chaque demande porte une carte d'étudiant, des pièces et, plus tard, le document final, jusqu'à 4 Mo chacun. Estimation : 30 demandes × environ 3 fichiers × 1 à 4 Mo ≈ **0,1 à 0,4 Go par mois**, soit **1 à 4 Go par an**. Deux conséquences :
- les fichiers ne peuvent pas être stockés sur le disque du serveur de l'API (non persistant sur les offres gratuites) ;
- les quotas gratuits des services de stockage ou de base de données (de l'ordre de 0,5 à 1 Go) seront atteints **en quelques mois** — le choix du stockage est une décision de `SOLUTION_DESIGN.md`, et l'archivage (PRD §6) ne suffit pas à libérer de la place.

**Décidé : suppression automatique des pièces dès qu'une demande est terminée.** Les cartes d'étudiant et pièces justificatives d'une demande sont supprimées du stockage dès qu'elle atteint un statut final — Remise, Rejetée, Annulée ou Expirée (PRD §6) : seul le document final reste. Le volume stocké en est fortement réduit.

**Et une purge manuelle pour le reste.** L'administrateur du système efface périodiquement les fichiers et données qui ne servent plus (par exemple les pièces des demandes archivées). La règle précise de ce qui peut être effacé reste à fixer.

**Conclusion** : la montée en charge du calcul est une hypothèse pour la V1 ; **le volume de stockage, lui, est un risque réel** dès la première année.

## Sécurité

> 1. Quelle est la chose la plus sensible que ce système détient ?
> 2. Qui ne doit jamais pouvoir y accéder ?
> 3. Quel est le pire scénario de compromission, et est-il survivable ?

**Le plus sensible** : les **cartes d'étudiant** et les **relevés de notes** — données personnelles et académiques.

**Qui ne doit jamais y accéder** : les autres étudiants, le public, et le responsable (qui ne voit que des statistiques). **Aucun fichier n'est public** : un fichier n'est servi qu'après vérification, côté serveur, que le demandeur y a droit.

**Pire scénario** : une fuite de la base et des fichiers. Les mots de passe y survivent (hachés avec bcrypt) ; les cartes et relevés non — d'où les mesures ci-dessous, qui visent à l'empêcher.

**Règles chiffrées :**
| Règle | Valeur |
|---|---|
| Fichiers acceptés | **PDF, JPG, PNG** uniquement, type réel vérifié, **4 Mo maximum** ; jamais exécutés, nom d'origine jamais utilisé comme chemin |
| Mots de passe | **8 caractères minimum** ; hachés avec bcrypt |
| Échecs de connexion | **Blocage de 15 minutes après 5 échecs** |
| Session | **Un jeton JWT unique, valable 8 heures** (une journée de travail) ; à expiration, l'utilisateur se reconnecte. Pas de jeton de renouvellement en V1 *(simplification du cahier des charges, qui prévoyait 15 min + renouvellement de 7 jours avec rotation)* |
| Transport | HTTPS obligatoire |
| Erreurs | 401 sans jeton valide, 403 si le rôle est insuffisant ; aucune trace technique exposée en production |

**Référence** : la checklist OWASP Top 10:2025 du cahier des charges (§11.2) est reprise, à l'exception de la rotation des jetons ci-dessus.

## Utilisabilité et accessibilité

> 1. Qui pourrait avoir du mal à utiliser ceci tel que conçu — appareil, langue, capacités ?
> 2. Y a-t-il une norme d'accessibilité minimale visée ?
> 3. Quelle est la tâche la plus simple qu'un utilisateur novice doit pouvoir accomplir sans aide ?

**Public à risque** : les étudiants qui n'ont qu'un téléphone et une connexion lente. L'interface est **conçue d'abord pour le mobile**, et **en français uniquement**.

**Norme visée** : **WCAG 2.2 niveau AA** — contraste d'au moins 4,5:1, navigation complète au clavier, libellé sur chaque champ, statut jamais signalé par la seule couleur, messages d'erreur rattachés au champ concerné, cibles tactiles d'au moins 24 × 24 px.

**Tâche de référence** : un étudiant novice **soumet une demande en moins de 3 minutes**, sans aide ni mode d'emploi.

## Compatibilité

> 1. Sur quels environnements (navigateurs, appareils, systèmes d'exploitation) ceci doit-il réellement fonctionner ?
> 2. Y a-t-il un environnement explicitement non pris en charge ?
> 3. Faut-il interopérer avec un système existant ?

- **Pris en charge** : les 2 dernières versions de Chrome, Firefox, Edge et Safari ; Chrome sur Android.
- **Non pris en charge** : Internet Explorer, très anciens téléphones.
- **Interopérabilité** : aucune — pas de système existant à connecter (PRD §13).

## Conformité et aspects juridiques

> 1. Quelle réglementation s'applique à ces données ou à ce public ?
> 2. Quel consentement ou quelle information est légalement exigé avant de collecter des données ?
> 3. Qui est responsable si cela tourne mal ?

**Cadre de référence : le RGPD** (Règlement général sur la protection des données, UE 2016/679). Il n'est pas juridiquement applicable à la FDS ; l'équipe l'adopte comme **référence de bonnes pratiques** faute de cadre local identifié. Principes appliqués :

| Principe RGPD | Application dans FDS Admin |
|---|---|
| Minimisation | Seules les données nécessaires au traitement d'une demande sont collectées : nom, prénom, e-mail, pièces, carte d'étudiant |
| Limitation des finalités | Ces données ne servent qu'à traiter les demandes ; jamais à autre chose |
| Information | Un texte court, à l'inscription, dit quelles données sont collectées et pourquoi |
| Limitation de la conservation | La carte d'étudiant et les pièces sont **supprimées dès que la demande atteint un statut final** (Remise, Rejetée, Annulée, Expirée), une fois devenues inutiles ; les demandes clôturées sont archivées après 6 mois (PRD §6) |
| Sécurité | Voir § Sécurité |
| Droits de la personne | L'étudiant consulte toutes ses demandes ; une demande de suppression de compte est traitée par l'administrateur du système |

**Responsable du traitement** : la **Faculté des Sciences**, qui exploite le service.

## Maintenabilité

> 1. À quel point est-il facile, pour une personne future — y compris vous-même plus tard — de modifier ceci sans danger ?
> 2. Quel est le plan pour maintenir la documentation en phase avec le code ?
> 3. Y a-t-il une suite de tests, et que couvre-t-elle réellement ?

**Modifier sans danger** : architecture en quatre couches côté backend et Feature-Sliced Design côté frontend, protégées par deux contrôles automatiques lancés à chaque modification : `pytest tests/unit/test_architecture.py` (aucune dépendance dans le mauvais sens) et `npx steiger src` (aucun import interdit entre couches FSD).

**Documentation en phase avec le code** : un Epic n'est fermé qu'avec sa paire de specs fonctionnelle et technique à jour ; le hook `.githooks/pre-commit` estampille `updated:` sur chaque markdown commité.

**Cibles de test :**
| Mesure | Cible |
|---|---|
| Score CRAP de chaque fonction | **< 30** (recalculé à la correction) |
| Couverture de la BLL (règles métier : machine à états, motif obligatoire, expiration, droits d'accès) | **≥ 80 %** |
| Contrôles d'architecture backend et frontend | **0 violation** |

## Portabilité

> 1. Ceci pourrait-il déménager chez un autre hébergeur sans réécriture complète ?
> 2. Y a-t-il quelque chose de codé en dur pour un fournisseur unique qui ne devrait pas l'être ?

- Toute la configuration passe par des **variables d'environnement** (URL de base, clés, origines CORS, service d'e-mail).
- La base est un **PostgreSQL standard**, accédé par SQLAlchemy et migré par Alembic.
- Le **stockage des fichiers est caché derrière une interface unique** : changer de fournisseur ne touche qu'une implémentation — utile vu le risque de quota (§ Montée en charge).
- **Rien de propre à un fournisseur** (Vercel, l'hébergeur de l'API, Neon) n'est codé en dur.

## Observabilité et supervision

> 1. De quoi voudriez-vous être alerté immédiatement en cas de panne ?
> 2. Qu'est-ce qui est journalisé aujourd'hui, par rapport à ce qui devrait l'être ?
> 3. Qui surveille cela réellement ?

Les alertes et la fréquence de surveillance sont décidées dans le PRD §10. Ce que le système **journalise**, en journaux structurés :
- les connexions, réussies et échouées ;
- chaque changement de statut, avec son auteur et sa date ;
- les refus d'accès (403) ;
- les échecs d'envoi d'e-mail.

**Jamais dans les journaux** : mot de passe, jeton, contenu d'un fichier.

## Reprise après sinistre et sauvegardes

> 1. Quel est le pire scénario de perte de données, et comment vous en remettriez-vous ?
> 2. À quelle fréquence les données sont-elles sauvegardées, et une restauration a-t-elle déjà été réellement testée ?
> 3. Quelle perte de données (RPO) et quelle indisponibilité (RTO) sont acceptables ?

**Pire scénario** : la base effacée, et avec elle l'historique des demandes.

**Sauvegardes** : la restauration intégrée de l'hébergeur de la base, plus un **export complet (`pg_dump`) chaque semaine**, conservé hors de l'hébergeur. **Une restauration est testée au moins une fois avant le rendu.**

| Objectif | Cible |
|---|---|
| Perte de données maximale acceptable (RPO) | **24 heures** |
| Durée maximale de remise en service (RTO) | **24 heures** |

## Risques et mesures d'atténuation

> 1. Qu'est-ce qui risque le plus de mal tourner avant la livraison ?
> 2. Pour chaque risque, quel est le plan s'il se produit malgré tout ?
> 3. De quel risque, s'il se produisait, serait-il le plus difficile de se relever ?

| Risque | Plan s'il se produit |
|---|---|
| **Le délai** — dépôt définitif le 6 novembre 2026 à 23h59, soutenance du 10 au 13 | Livrer le Must d'abord, puis le Should, puis le Could ; justifier honnêtement dans le rapport ce qui n'est pas livré |
| **Un déploiement qui échoue au dernier moment** | Déployer une version minimale le plus tôt possible, puis redéployer à chaque story terminée |
| **Des e-mails qui n'arrivent pas** (spam, envoi bloqué) | Le changement de statut reste enregistré ; l'envoi réel est testé dès le premier déploiement |
| **Le quota de stockage des fichiers dépassé** — *risque accepté* (§ Montée en charge) | Purge manuelle des données inutiles par l'administrateur du système ; en dernier recours, changer de fournisseur grâce à l'interface de stockage |
| **L'API en veille pendant la démonstration** | La réveiller juste avant ; vidéo de secours de 3 minutes du parcours complet |
| **Du code généré par l'agent IA sans tests suffisants** (CRAP > 30) | Une story n'est terminée qu'avec ses tests et un score CRAP vérifié |
| **Un seul détenteur des comptes d'hébergement** (§ Dépendances) | Risque accepté ; les identifiants de connexion ne sont jamais partagés ni commités |

**Le risque le plus difficile à rattraper : le délai.** Tous les autres ont une solution de repli ; une date de rendu manquée n'en a pas.

## Dépendances

> 1. De quels services externes, bibliothèques ou personnes ceci dépend-il pour fonctionner ?
> 2. Que se passe-t-il si l'un devient indisponible ou change son API ?
> 3. Y a-t-il parmi eux un point de défaillance unique ?

| Dépendance | Rôle | Si elle tombe ou change |
|---|---|---|
| Vercel | Héberge le frontend | Application inaccessible ; redéploiement possible ailleurs (site statique) |
| Render ou Railway | Héberge l'API | Voir § Fiabilité |
| Neon (PostgreSQL) | Base de données | Voir § Fiabilité et § Reprise |
| Service d'e-mail *(choisi dans `SOLUTION_DESIGN.md`)* | Notifications | Statut enregistré quand même ; échec journalisé |
| Service de stockage de fichiers *(choisi dans `SOLUTION_DESIGN.md`)* | Cartes, pièces, documents finaux | Changement de fournisseur par l'interface de stockage |
| FastAPI, SQLAlchemy, React… | Bibliothèques | Versions figées par fichiers de verrouillage : aucune mise à jour n'arrive sans être décidée |
| L'administrateur du système | Crée et retire les comptes du personnel | Aucun nouvel agent ne peut être ajouté |

**Points de défaillance uniques :**
- **la base de données** — sans elle, rien ne fonctionne ;
- **le capitaine de l'équipe, CHARLES Jean Guetcheen, seul détenteur des comptes d'hébergement** (GitHub, Vercel, hébergeur de l'API, Neon) — choix assumé par l'équipe ; s'il est indisponible, personne d'autre ne peut redéployer.

---

*NFR.md — FDS_ADMIN-UEH — V1.*
