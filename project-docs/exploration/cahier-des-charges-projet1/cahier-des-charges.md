---
created: 2026-11-05T11:27:47Z
updated: 2026-11-05T11:27:47Z
---

**FACULTÉ DES SCIENCES**

**Cahier des charges**

**FDS Admin**

Application de gestion des demandes administratives étudiantes

**Projet 1 — Cours de Génie Logiciel**

Étudiants finissants — Section Génie Électronique

Version révisée — octobre 2026

Table des matières

[1. Contexte et description du problème 3](#_Toc100001)

[1.1 Contexte 3](#_Toc100002)

[1.2 Le problème 3](#_Toc100003)

[1.3 Objet du document et démarche suivie 3](#_Toc100004)

[2. Description de la solution proposée 4](#_Toc100005)

[3. Recherche utilisateur 4](#_Toc100006)

[3.1 Les personas 5](#_Toc100007)

[3.2 Résumé d’entretien — Persona principal : étudiant 6](#_Toc100008)

[3.3 Customer Journey Map 7](#_Toc100009)

[3.4 Le Job To Be Done (JTBD) 8](#_Toc100010)

[3.5 L’hypothèse 8](#_Toc100011)

[4. Priorisation des fonctionnalités (MoSCoW) 9](#_Toc100012)

[5. Le squelette ambulant (Walking Skeleton) 10](#_Toc100013)

[6. Cas d’utilisation et user stories 11](#_Toc100014)

[6.1 Diagramme de cas d’utilisation 11](#_Toc100015)

[6.2 User stories (format INVEST, critères Gherkin) 12](#_Toc100016)

[7. Diagrammes de séquence 15](#_Toc100017)

[7.1 Séquence de soumission 15](#_Toc100018)

[7.2 Séquence de traitement et de remise 16](#_Toc100019)

[8. Statuts et transitions d’une demande 18](#_Toc100020)

[9. Modèle de données 18](#_Toc100021)

[9.1 Diagramme de classes / ERD (3NF) 19](#_Toc100022)

[9.2 System of Record 20](#_Toc100023)

[10. Architecture technique 20](#_Toc100024)

[10.1 Architecture système : N-tiers avec un back-end monolithe modulaire 21](#_Toc100025)

[10.2 Architecture applicative : quatre couches et Feature-Sliced Design 22](#_Toc100026)

[10.3 Style d’API : REST 22](#_Toc100027)

[11. Choix technologiques 23](#_Toc100028)

[11.1 Stack technique 23](#_Toc100029)

[11.2 Sécurité 24](#_Toc100030)

[11.3 Performance 25](#_Toc100031)

[11.4 Colonnes à indexer 26](#_Toc100032)

[11.5 Accessibilité 26](#_Toc100033)

[11.6 Architecture Decision Records (ADR) 27](#_Toc100034)

[Conclusion 28](#_Toc100035)

[Annexe A — Maquettes UI/UX 29](#_Toc100036)

[A.1 Écran de connexion 29](#_Toc100037)

[A.2 Soumission d’une demande (étudiant) 30](#_Toc100038)

[A.3 Suivi d’une demande et résultat (étudiant) 31](#_Toc100039)

[A.4 Traitement d’une demande (agent administratif) 32](#_Toc100040)

[A.5 Tableau de bord (responsable administratif) 33](#_Toc100041)

# 1. Contexte et description du problème

## 1.1 Contexte

La Faculté des Sciences (FDS) reçoit chaque année un grand nombre de demandes administratives de ses étudiants : relevés de notes, attestations d’inscription, certificats de scolarité, équivalences de diplômes, lettres de recommandation. Aujourd’hui, ces demandes sont traitées à la main : l’étudiant se déplace au secrétariat ou passe par des canaux informels (WhatsApp, e-mail).

## 1.2 Le problème

Ce fonctionnement pénalise chacun des acteurs concernés :

- **Les étudiants** n’ont aucune visibilité sur l’état de leur demande après le dépôt. Ils se déplacent et relancent à plusieurs reprises, sans garantie que leur document sera prêt à temps (candidature à l’étranger, bourse, stage).
- **Les agents administratifs** reçoivent des demandes par plusieurs canaux en même temps. Chaque dossier est difficile à suivre, ce qui augmente les risques de retard, d’erreur ou de perte d’information.
- **Les responsables administratifs** ne disposent d’aucune donnée consolidée sur les volumes et les délais : les blocages ne se voient que lorsqu’un étudiant se plaint.

Ces difficultés ont une cause commune : **personne ne sait, à un instant donné, où en est une demande**. Le problème à résoudre est donc d’abord un manque de suivi et de traçabilité, plus qu’un manque de moyens pour déposer une demande.

## 1.3 Objet du document et démarche suivie

Ce cahier des charges définit ce que l’application FDS Admin doit faire et comment elle sera construite. **Son objectif** est de fournir une conception complète et justifiée, de sorte que l’équipe puisse commencer le développement sans ambiguïté et que chaque décision puisse être retracée jusqu’à un besoin d’utilisateur.

Pour y parvenir, le document suit une démarche qui va du problème vers la solution :

| **#** | **Étape** | **Question à laquelle elle répond** | **Sections** |
| --- | --- | --- | --- |
| 1 | **Comprendre le problème et les utilisateurs** | Qui est concerné ? Quel problème vit-il, et quel résultat attend-il ? | §1, §3 |
| 2 | **Présenter la solution** | En quelques lignes, que propose-t-on ? | §2 |
| 3 | **Fixer le périmètre** | Que construit-on en premier, et que laisse-t-on de côté ? | §4, §5 |
| 4 | **Décrire le comportement** | Comment chaque acteur utilise-t-il le système ? | §6, §7, §8 |
| 5 | **Structurer les données** | Quelles informations conserve-t-on, et où est la source de vérité ? | §9 |
| 6 | **Concevoir et choisir** | Comment le système est-il construit, avec quelles technologies, et pourquoi ? | §10, §11 |
| 7 | **Visualiser** | À quoi ressemblent les écrans ? | Annexe A |

**Pourquoi ce parcours ?** Chaque étape produit ce dont la suivante a besoin. Les besoins des utilisateurs (§3) déterminent les priorités (§4) ; les priorités délimitent les cas d’utilisation (§6) ; les cas d’utilisation révèlent les données à conserver (§9) ; enfin, ces comportements et ces données justifient l’architecture et les technologies (§10 et §11). Partir de la technologie aurait conduit à construire une solution sans savoir si elle résout le problème ; ce parcours garantit l’inverse. C’est aussi pourquoi chaque section s’ouvre sur ce qu’elle reprend de la précédente.

# 2. Description de la solution proposée

Pour répondre à ce problème, des étudiants finissants de la section Génie Électronique proposent **FDS Admin**, une application web de gestion des demandes administratives.

**Principe.** Chaque demande est suivie de sa soumission à sa clôture grâce à un numéro de ticket unique et à un historique complet des changements de statut. L’étudiant dépose sa demande en ligne et consulte son avancement quand il le souhaite ; l’administration traite les demandes dans un espace dédié.

- **L’étudiant** soumet une demande (type de document et pièces justificatives), reçoit un numéro de ticket, suit l’état de sa demande et reçoit un e-mail à chaque changement important.
- **L’agent administratif** reçoit les demandes, vérifie les pièces, fait évoluer le statut ou rejette la demande en indiquant le motif.
- **Le responsable administratif** consulte un tableau de bord : volumes, répartition par statut, délais de traitement.

**Cycle de vie.** Une demande passe par les statuts Soumise, Reçue, En traitement, Prête, puis Remise. Elle peut aussi être Rejetée, avec indication du motif.

**Limite volontaire.** Le document final est retiré physiquement au secrétariat. FDS Admin prévient l’étudiant dès qu’il est prêt, mais ne le livre pas en ligne : cette étape se déroule hors du système (§4 et §6.1).

# 3. Recherche utilisateur

Avant de détailler une solution, il faut comprendre les personnes qu’elle doit servir. Cette section identifie trois profils d’utilisateurs, vérifie leur problème par un entretien et un parcours utilisateur, puis formule pour chacun le travail qu’il cherche à accomplir (son « Job To Be Done »). De ce JTBD découle une hypothèse mesurable, qui servira de critère de réussite pour tout le reste du document.

## 3.1 Les personas

Trois profils interagissent avec FDS Admin. Pour chacun, nous décrivons le problème à résoudre, indépendamment de toute solution, puis ses frustrations actuelles. Le JTBD de chaque profil est formulé au §3.4.

### Persona principal — Joas, étudiant EN-3

|  |  |
| --- | --- |
| **Profil** | Étudiant en 3e année (EN-3) à la Faculté des Sciences. Il a besoin de documents administratifs à des moments précis de son parcours : stage, candidature, bourse. |
| **Problème à résoudre** | **Obtenir rapidement une issue favorable aux démarches administratives entreprises au sein de la Faculté.** Son but n’est pas de « soumettre en ligne » : c’est d’avoir son document à temps. |
| **Frustrations actuelles** | - Déplacements fréquents au secrétariat - Aucune information sur l’état d’avancement de la demande - Délais de traitement imprévisibles |
| **Citation** | *« Je ne sais jamais comment ma demande évolue après l’avoir déposée, et dans combien de temps je peux avoir mon document. »* |

### Persona 2 — Agent administratif

|  |  |
| --- | --- |
| **Profil** | Membre du personnel du secrétariat, chargé de recevoir et de traiter les demandes des étudiants. |
| **Problème à résoudre** | **Traiter chaque demande correctement et dans les délais, sans en oublier aucune**, malgré un volume élevé et des demandes qui arrivent par plusieurs canaux. |
| **Frustrations actuelles** | - Charge de travail élevée et mal organisée - Difficulté à retrouver une information sur un dossier - Multiplicité des canaux de communication |

### Persona 3 — Responsable administratif

|  |  |
| --- | --- |
| **Profil** | Supervise l’ensemble du processus de gestion des demandes. |
| **Problème à résoudre** | **Garantir un service qui respecte ses délais et ses procédures**, en repérant rapidement les blocages. |
| **Frustrations actuelles** | - Absence de données consolidées - Manque de visibilité sur la charge de travail réelle - Blocages difficiles à identifier |

## 3.2 Résumé d’entretien — Persona principal : étudiant

Pour vérifier que ce problème est bien celui que vivent les étudiants, un entretien a été mené avec un étudiant correspondant au persona principal. Trois questions ouvertes ont été posées : un fait récent (Q1), ce qui s’est passé ensuite (Q2) et ce que changerait un suivi en temps réel (Q3).

|  |  |
| --- | --- |
| **Q1 — Racontez-moi la dernière fois où vous avez fait une demande de document.** | *« J’avais besoin d’un relevé de notes pour une candidature à un programme d’études à l’étranger via Campus France. Après le dépôt, je ne savais jamais comment ma demande évoluait, ni dans combien de temps je pouvais avoir mon document. J’ai dû me déplacer plusieurs fois et relancer plusieurs personnes. Le processus a pris beaucoup plus de temps que prévu et j’étais paniqué à l’idée de manquer l’opportunité de postuler. »* |
| **Q2 — Qu’est-ce qui s’est passé par la suite ?** | *« Une faculté de sciences devrait disposer d’un système moderne permettant de suivre les demandes administratives. J’avais peur de rater une opportunité importante à cause du manque de suivi de ma demande. Finalement, grâce à l’intervention du professeur Étienne, j’ai pu obtenir mon document à temps. »* |
| **Q3 — Et si vous pouviez suivre l’évolution de votre demande en temps réel ?** | *« Ce serait génial. J’aurais pu savoir exactement où en était mon dossier sans avoir à me déplacer ou à contacter plusieurs personnes. J’aurais eu davantage confiance dans le processus administratif. »* |

### Ce que nous retenons

- **Le vrai besoin est la visibilité.** Le problème apparaît après le dépôt : c’est l’absence d’information qui est vécue comme pénible.
- **Le retard a un coût réel.** Une échéance externe (candidature via Campus France) était en jeu.
- **Le résultat ne repose pas sur un processus fiable.** Le document n’a été obtenu à temps que grâce à l’intervention personnelle du professeur Étienne.
- **La confiance passe par l’information.** Suivre sa demande en temps réel suffirait à restaurer la confiance dans le processus.

## 3.3 Customer Journey Map

Le parcours suit Joas, qui doit obtenir une attestation et un relevé de notes en 7 jours pour candidater à un programme d’études à l’étranger. Il comporte six étapes : décision, renseignement, déplacement, dépôt, attente et récupération. Pour chacune, la carte indique ce qui se passe, l’émotion ressentie, le point de douleur et l’opportunité. Le point le plus bas de la courbe est l’attente sans visibilité : c’est là que FDS Admin apporterait le plus de valeur.

![Customer Journey Map : six étapes, émotions, points de douleur et opportunités](images/image-01.png)

Figure 1 — Customer Journey Map du persona principal (Joas, étudiant)

## 3.4 Le Job To Be Done (JTBD)

L’entretien et le parcours (§3.2 et §3.3) montrent ce que l’étudiant cherche à accomplir. Le JTBD le formule, pour chaque persona, indépendamment de toute solution, sous la forme « Quand… je veux… afin de… ». Il fonde l’hypothèse (§3.5) et sert de critère de tri pour la priorisation (§4).

|  |
| --- |
| **JOB TO BE DONE — JOAS (PERSONA PRINCIPAL)**  *Quand je dois obtenir un document administratif (relevé de notes, attestation, certificat), je veux pouvoir soumettre ma demande facilement et suivre son avancement en temps réel, afin d’éviter les déplacements répétés et l’incertitude sur l’état de mon dossier.* |

| **Persona** | **Quand (situation)** | **Je veux (motivation)** | **Afin de (résultat attendu)** |
| --- | --- | --- | --- |
| **Agent administratif** | Quand je reçois en même temps les demandes de nombreux étudiants, | je veux voir clairement ce qui reste à faire pour chacune, | afin de traiter chaque dossier correctement et dans les délais, sans rien oublier. |
| **Responsable administratif** | Quand je dois rendre compte de la performance du service, | je veux voir en un coup d’œil les volumes, les délais et les demandes bloquées, | afin de corriger rapidement les retards. |

## 3.5 L’hypothèse

Le JTBD de Joas contient deux attentes : soumettre facilement et suivre en temps réel, pour éviter les déplacements répétés et l’incertitude. L’hypothèse en découle : elle formule, de façon vérifiable, le changement attendu de FDS Admin.

|  |
| --- |
| **HYPOTHÈSE**  *Nous pensons que permettre aux étudiants de la Faculté des Sciences de soumettre facilement leurs demandes en ligne et d’en suivre l’avancement en temps réel réduira leurs déplacements répétés et leur incertitude sur l’état de leur dossier. Nous saurons que c’est vrai si, après la mise en service, au moins 80 % des étudiants se déclarent satisfaits du suivi de leurs demandes et si le nombre de demandes d’information adressées au secrétariat diminue d’au moins 50 % par rapport à la situation avant la mise en service.* |

| **Indicateur** | **Élément du JTBD visé** | **Situation avant** | **Cible après mise en service** | **Mesure** |
| --- | --- | --- | --- | --- |
| **Satisfaction du suivi** | Suivre l’avancement en temps réel, sans incertitude sur l’état du dossier | Non mesurée aujourd’hui | ≥ 80 % d’étudiants satisfaits | Enquête auprès des étudiants |
| **Demandes d’information au secrétariat** | Éviter les déplacements répétés | Valeur de référence (100 %), relevée avant la mise en service | ≤ 50 % de la valeur de référence (réduction d’au moins 50 %) | Comptage sur une durée identique avant et après |

# 4. Priorisation des fonctionnalités (MoSCoW)

Les JTBD (§3.4) disent ce que l’application doit permettre ; il reste à décider quoi construire en premier. La méthode MoSCoW classe chaque fonctionnalité selon sa contribution aux JTBD : **Must have** si, sans elle, un JTBD ne peut pas être réalisé ; **Should have** si elle améliore nettement la solution ; **Could have** si c’est un plus ; **Won’t have** si elle est volontairement exclue de cette version.

### MUST HAVE (indispensable)

- Création d’un compte étudiant et authentification
- Soumission d’une demande administrative en ligne, avec pièces justificatives
- Attribution automatique d’un numéro de ticket
- Gestion du cycle de vie des demandes (soumise, reçue, en traitement, prête, remise, rejetée)
- Suivi de l’état d’avancement par l’étudiant, avec historique des changements de statut
- Interface de traitement pour les agents administratifs
- Mise à jour du statut des demandes par le personnel administratif
- Historique des demandes par utilisateur
- Notifications de base par e-mail (au minimum : document prêt, demande rejetée)

### SHOULD HAVE (important mais non critique)

- Notifications par e-mail enrichies
- Tableau de bord pour les responsables administratifs
- Filtrage et recherche avancée des demandes
- Gestion des délais de traitement par type de demande

### COULD HAVE (optionnel)

- Statistiques avancées et rapports automatiques
- Système de chat entre l’étudiant et l’administration
- Évaluation de la satisfaction après traitement (utile pour mesurer l’hypothèse du §3.5)
- Archivage avancé des demandes anciennes

### WON’T HAVE (hors périmètre pour cette version)

- **Téléchargement du document final en ligne** : le résultat de la démarche est retiré physiquement au secrétariat ; l’application informe l’étudiant mais ne livre pas le document
- Paiement en ligne intégré
- Signature électronique des documents officiels
- Intégration avec des systèmes externes (universités partenaires, Campus France)
- Automatisation complète de la génération des documents administratifs

*Le périmètre MUST HAVE sert de base au squelette ambulant (§5), qui vérifie qu’il est techniquement réalisable de bout en bout.*

# 5. Le squelette ambulant (Walking Skeleton)

Avant de développer l’ensemble des fonctionnalités MUST HAVE, le squelette ambulant valide, de bout en bout, le chemin technique le plus simple qui traverse tout le système. Il doit couvrir les trois moments de la vie d’une demande : **la soumission, le traitement et l’obtention du document**. Chaque flux traverse les trois tiers : interface web, API et base de données.

### Flux A — Soumission

|  |
| --- |
| **1.** L’utilisateur (l’étudiant) clique sur « Soumettre une demande ».  **2.** L’interface web envoie une requête HTTP POST /api/demandes au serveur.  **3.** L’API FastAPI reçoit la requête, valide le type de document et applique un utilisateur émulé (Étudiant #999, sans authentification réelle à ce stade).  **4.** Le serveur écrit la demande dans la base de données (insertion dans la table Demande, statut « Soumise »).  **5.** La base de données confirme l’enregistrement.  **6.** Le serveur répond « 201 Created » avec le numéro de ticket.  **7.** L’écran affiche : « Demande enregistrée avec succès ». |

### Flux B — Traitement

|  |
| --- |
| **1.** L’agent (émulé) ouvre la liste des demandes à traiter.  **2.** L’interface web envoie GET /api/demandes?statut=soumise ; l’API lit la base et renvoie la liste.  **3.** L’agent ouvre la demande de l’étudiant #999 et clique sur « Marquer comme prête ».  **4.** L’interface web envoie PATCH /api/demandes/{id}/statut avec le statut « Prête ».  **5.** L’API vérifie la transition, met à jour Demande.statut et ajoute une ligne à l’historique.  **6.** La base de données confirme ; l’écran de l’agent affiche le nouveau statut. |

### Flux C — Obtention du document

|  |
| --- |
| **1.** L’étudiant ouvre « Mes demandes » : GET /api/demandes/{id}.  **2.** L’API renvoie la demande : statut « Prête » et historique des changements.  **3.** L’écran affiche : « Votre document est prêt : à retirer au secrétariat ».  **4.** (hors système) L’étudiant se présente au secrétariat avec son numéro de ticket et reçoit le document.  **5.** L’agent clique sur « Enregistrer la remise » : PATCH /api/demandes/{id}/statut avec « Remise ».  **6.** L’écran de l’étudiant affiche le statut final « Remise ». |

# 6. Cas d’utilisation et user stories

Le périmètre étant fixé, il faut décrire comment chaque acteur utilise le système. Les cas d’utilisation donnent la vue d’ensemble ; les user stories, au format INVEST et accompagnées de critères d’acceptation en Gherkin, précisent chaque comportement attendu et le rendent testable.

## 6.1 Diagramme de cas d’utilisation

Acteurs : Étudiant, Agent administratif, Responsable administratif.

![Diagramme de cas d'utilisation : trois acteurs, le système FDS Admin et un cas hors système](images/image-02.png)

Figure 2 — Diagramme de cas d’utilisation UML

- **S’authentifier** concerne les trois acteurs.
- **Rejeter une demande** prolonge **Vérifier les pièces justificatives** (relation «extend») : un rejet n’intervient que si la vérification échoue.
- **Obtenir le résultat de la démarche (retrait au secrétariat)** est placé **hors du système** : il s’agit d’un retrait physique que l’application ne gère pas. Elle intervient seulement avant (statut « Prête » et notification de l’étudiant) et après (enregistrement de la remise par l’agent).

## 6.2 User stories (format INVEST, critères Gherkin)

Chaque user story respecte le format INVEST et s’accompagne de critères d’acceptation en Gherkin. Elle renvoie au persona et au JTBD qu’elle sert (§3.4).

### US1 — Soumettre une demande

**En tant qu’**étudiant,

**Je veux** soumettre une demande administrative en ligne,

**Afin de** ne plus avoir à me déplacer au secrétariat pour initier ma démarche.

*Persona : Joas (étudiant)*

**Critères d’acceptation (Gherkin)**

|  |
| --- |
| **Scénario :** Soumission réussie d'une demande  **Étant donné que** l'étudiant est connecté  **Et** il a sélectionné un type de demande  **Et** il a fourni les informations obligatoires et les pièces requises  **Quand** il clique sur « Soumettre »  **Alors** la demande est enregistrée  **Et** un numéro de ticket unique est généré  **Et** le statut devient « Soumise » |

### US2 — Suivre une demande

**En tant qu’**étudiant,

**Je veux** consulter l’état d’avancement de ma demande,

**Afin de** savoir où en est son traitement et quand retirer mon document.

*Persona : Joas (étudiant)*

**Critères d’acceptation (Gherkin)**

|  |
| --- |
| **Scénario :** Consultation du statut  **Étant donné que** l'étudiant possède une demande existante  **Quand** il consulte sa demande  **Alors** le système affiche le statut actuel  **Et** l'historique des changements de statut |

### US3 — Recevoir et traiter une demande

**En tant qu’**agent administratif,

**Je veux** accuser réception des demandes puis les traiter,

**Afin de** fournir les documents administratifs demandés et informer les étudiants.

*Persona : agent administratif*

**Critères d’acceptation (Gherkin)**

|  |
| --- |
| **Scénario :** Accusé de réception  **Étant donné que** une demande a le statut « Soumise »  **Quand** l'agent accuse réception de la demande  **Alors** le statut devient « Reçue »  **Et** l'étudiant est notifié par e-mail  **Et** l'action est enregistrée dans l'historique    **Scénario :** Mise en traitement  **Étant donné que** une demande a le statut « Reçue » et que ses pièces sont valides  **Quand** l'agent démarre son traitement  **Alors** le statut devient « En traitement »  **Et** l'action est enregistrée dans l'historique |

### US4 — Vérifier et rejeter une demande

**En tant qu’**agent administratif,

**Je veux** vérifier les pièces justificatives fournies par l’étudiant,

**Afin de** valider ou rejeter la demande en connaissance de cause.

*Persona : agent administratif*

**Critères d’acceptation (Gherkin)**

|  |
| --- |
| **Scénario :** Rejet d'une demande pour pièce manquante  **Étant donné que** une demande a le statut « Reçue »  **Et** une pièce justificative obligatoire est manquante ou invalide  **Quand** l'agent rejette la demande en indiquant un motif  **Alors** le statut devient « Rejetée »  **Et** le motif de rejet est enregistré  **Et** l'étudiant est notifié du rejet et du motif |

### US5 — Marquer prête et enregistrer la remise

**En tant qu’**agent administratif,

**Je veux** indiquer qu’un document est prêt, puis enregistrer sa remise,

**Afin de** que l’étudiant sache quand retirer son document et que le dossier soit clôturé.

*Persona : agent administratif ; Joas (étudiant)*

**Critères d’acceptation (Gherkin)**

|  |
| --- |
| **Scénario :** Document prêt à retirer  **Étant donné que** une demande a le statut « En traitement »  **Quand** l'agent la marque « Prête »  **Alors** le statut devient « Prête »  **Et** l'étudiant est notifié par e-mail : document à retirer au secrétariat  **Et** l'action est enregistrée dans l'historique    **Scénario :** Remise du document  **Étant donné que** une demande a le statut « Prête »  **Et** l'étudiant a retiré son document au secrétariat  **Quand** l'agent enregistre la remise  **Alors** le statut devient « Remise »  **Et** l'action est enregistrée dans l'historique |

### US6 — Superviser l’activité du service

**En tant que** responsable administratif,

**Je veux** consulter un tableau de bord avec les statistiques des demandes,

**Afin de** suivre les performances du service et identifier les blocages.

*Persona : responsable administratif*

**Critères d’acceptation (Gherkin)**

|  |
| --- |
| **Scénario :** Consultation du tableau de bord  **Étant donné que** le responsable est connecté  **Quand** il accède au tableau de bord  **Alors** le système affiche le nombre total de demandes et leur répartition par statut  **Et** le délai moyen de traitement des 30 derniers jours |

# 7. Diagrammes de séquence

Les user stories décrivent ce que fait le système ; les diagrammes de séquence montrent comment l’interface web, l’API et la base de données collaborent pour deux moments clés : la soumission et le traitement d’une demande. La base de données y est représentée comme un seul participant, sans détail de son fonctionnement interne.

## 7.1 Séquence de soumission

Le diagramme détaille la story US1 : vérification de l’identité, validation, génération du numéro de ticket, écriture en base, réponse à l’interface, puis notification de l’étudiant par e-mail.

![Séquence de soumission entre l'étudiant, l'interface web, l'API et la base de données](images/image-03.png)

Figure 3 — Diagramme de séquence — Soumission d’une demande

**Points à retenir**

- L’identité est vérifiée par l’API (jeton JWT) avant toute écriture.
- Le numéro de ticket est généré côté serveur, ce qui garantit son unicité.
- L’e-mail est envoyé après la réponse « 201 Created », par une tâche d’arrière-plan FastAPI : l’étudiant n’attend pas le serveur de messagerie. Si l’envoi échoue, la demande reste enregistrée et l’erreur est journalisée.

## 7.2 Séquence de traitement et de remise

Le traitement couvre les stories US3 à US5. Pour rester lisible, il est présenté en deux diagrammes qui s’enchaînent : d’abord la réception et la vérification de la demande, puis son traitement, sa remise ou son rejet. Les étapes grisées se déroulent hors du système.

![Séquence de réception : l'agent consulte la liste, ouvre une demande, accuse réception et vérifie les pièces](images/image-04.png)

Figure 4 — Diagramme de séquence — Réception et vérification d’une demande

### Traitement, remise ou rejet

Suite du diagramme précédent : selon le résultat de la vérification, la demande est traitée puis remise à l’étudiant, ou rejetée avec un motif. Chaque changement de statut passe par la même route de l’API, qui contrôle la transition et alimente l’historique.

![Séquence de traitement avec les branches pièces valides (traitement, remise) et pièces invalides (rejet)](images/image-05.png)

Figure 5 — Diagramme de séquence — Traitement, remise ou rejet d’une demande

# 8. Statuts et transitions d’une demande

Le traitement repose sur une machine à états : une demande ne peut changer de statut que selon les transitions ci-dessous. L’application refuse toute autre transition (réponse HTTP 409, voir §10.3), et chaque transition est enregistrée dans l’historique.

| **Statut** | **Signification** | **Déclenché par** | **Transitions possibles** | **E-mail à l’étudiant** |
| --- | --- | --- | --- | --- |
| **Soumise** | Demande enregistrée, ticket généré | Étudiant | Reçue | Oui |
| **Reçue** | Accusé de réception par l’agent | Agent | En traitement, Rejetée | Oui |
| **En traitement** | Pièces validées, document en préparation | Agent | Prête | Non |
| **Prête** | Document prêt, à retirer au secrétariat | Agent | Remise | Oui |
| **Remise** | Document remis : dossier clôturé | Agent | Aucune (état final) | Non |
| **Rejetée** | Demande refusée, motif obligatoire | Agent | Aucune (état final) | Oui, avec le motif |

Le rejet n’est possible que depuis le statut « Reçue » : il intervient à l’issue de la vérification des pièces. Un étudiant dont la demande est rejetée peut déposer une nouvelle demande.

# 9. Modèle de données

Les statuts étant définis, il faut identifier les informations que le système doit conserver. Le modèle est présenté de façon logique, indépendamment de tout produit de base de données.

## 9.1 Diagramme de classes / ERD (3NF)

![Diagramme entité-relation : sept entités autour de la demande](images/image-06.png)

Figure 6 — Diagramme de classes et ERD normalisé (3NF)

Les entités sont décrites ci-dessous.

| **Entité** | **Rôle** | **Attributs principaux** | **Relations** |
| --- | --- | --- | --- |
| **Etudiant** | Personne qui dépose des demandes. | Matricule (unique), nom, prénom, e-mail (unique), mot de passe haché | Dépose 0..\* demandes |
| **TypeDemande** | Catalogue des documents que l’on peut demander, avec leurs règles. | Libellé, délai standard (en jours), pièces requises | Qualifie 0..\* demandes |
| **PersonnelAdministratif** | Agents (traitement) et responsables (supervision). | Nom, prénom, e-mail (unique), mot de passe haché, rôle (agent ou responsable) | Prend en charge 0..\* demandes |
| **Demande** | Entité centrale : une demande de document et son état courant. | Numéro de ticket (unique), date de soumission, statut, motif de rejet (si rejetée) | Un étudiant, un type, 0..1 agent ; possède historique, pièces et notifications |
| **HistoriqueStatut** | Journal de chaque changement de statut (traçabilité). | Ancien statut, nouveau statut, date et heure, auteur | Appartient à 1 demande |
| **PieceJustificative** | Fichier joint par l’étudiant à sa demande. | Nom du fichier, chemin de stockage, date d’ajout | Appartient à 1 demande |
| **Notification** | Trace de chaque e-mail envoyé à l’étudiant. | Canal (e-mail), date d’envoi | Appartient à 1 demande |

**Normalisation (3NF).** Chaque attribut dépend uniquement de la clé de son entité. Le libellé et le délai d’un type de document sont stockés une seule fois dans TypeDemande et référencés par Demande ; l’identité de l’étudiant n’est pas recopiée dans la demande ; l’historique, les pièces et les notifications, qui existent en plusieurs exemplaires par demande, sont des entités séparées. L’auteur d’un changement de statut est conservé sous forme d’identifiant, car il peut être un étudiant (dépôt) ou un membre du personnel.

## 9.2 System of Record

Un **System of Record** (système de référence, ou source de vérité) est l’endroit unique où une donnée est créée et modifiée. Toutes les autres lectures de cette donnée s’y réfèrent sans la dupliquer, ce qui évite deux copies contradictoires d’une même information, par exemple un statut différent à deux endroits. Le tableau identifie la source de vérité de chaque donnée significative.

| **Donnée** | **System of Record** | **Justification** |
| --- | --- | --- |
| **Statut courant d’une demande** | Demande.statut | Valeur unique et actuelle : toute lecture d’état se fait depuis cette colonne. |
| **Historique des changements** | HistoriqueStatut | Journal en ajout seul (append-only), jamais modifié a posteriori. |
| **Identité de l’étudiant** | Etudiant | Alimentée à l’inscription ; seule source pour l’identité. |
| **Identité du personnel et rôles** | PersonnelAdministratif | Seule source pour les droits des agents et des responsables. |
| **Fichier physique d’une pièce** | Stockage de fichiers | Le fichier vit hors de la base ; la table ne garde que sa référence (chemin). |
| **Types de documents et délais** | TypeDemande | Géré par l’administration, jamais dupliqué dans Demande. |
| **Preuve d’envoi d’une notification** | Notification | Indépendante du statut courant. |

# 10. Architecture technique

Les besoins (§3 et §4), les comportements (§6 à §8) et les données (§9) étant connus, il reste à décider comment construire le système. Pour FDS Admin, nous avons opté pour :

- **une architecture en trois tiers** pour le système : présentation, application et données ;
- **un monolithe modulaire** pour le tier application : une seule unité déployable, découpée en quatre modules métier (ADR-001) ;
- **une organisation du code en quatre couches** pour le back-end (entities, DAL, BLL, API) et **Feature-Sliced Design** pour le front-end (ADR-002) ;
- **une API REST** au format JSON pour la communication entre l’interface web et le back-end (ADR-003).

Le §10.1 traite le niveau système, le §10.2 le niveau application et le §10.3 le style d’API.

## 10.1 Architecture système : N-tiers avec un back-end monolithe modulaire

Le système est organisé en **trois tiers** : présentation, application et données. Le diagramme ci-dessous montre ce que contient chaque tier et la façon dont ils communiquent.

![Architecture en trois tiers : interface React, back-end monolithe modulaire FastAPI, données et services externes](images/image-07.png)

Figure 7 — Diagramme de composants — Architecture système en trois tiers

| **Tier** | **Contenu** | **Technologies** | **Responsabilité** |
| --- | --- | --- | --- |
| **Tier 1 — Présentation** | Espaces étudiant, agent et responsable | React, Vite, TailwindCSS (Vercel) | Affichage et saisie ; aucune règle métier |
| **Tier 2 — Application** | Back-end monolithe modulaire : modules Authentification, Demandes, Notifications, Statistiques | Python, FastAPI (Render, Railway ou Fly) | Règles métier, contrôle d’accès, API REST |
| **Tier 3 — Données et services** | Base relationnelle, stockage de fichiers, serveur SMTP, journaux | PostgreSQL (Neon ou Supabase), stockage objet, SMTP | Persistance et services externes |

## 10.2 Architecture applicative : quatre couches et Feature-Sliced Design

Le code est organisé en quatre couches côté back-end et selon Feature-Sliced Design (FSD) côté front-end. Dans les deux cas, le sens des dépendances est contrôlé automatiquement.

### Back-end : quatre couches

| **Couche** | **Dossier** | **Rôle dans FDS Admin** |
| --- | --- | --- |
| **API** | api/ | Routes FastAPI, schémas Pydantic, authentification et contrôle des rôles. Traduit chaque requête HTTP en appel à la BLL. |
| **BLL** | bll/ | Business Logic Layer : règles métier, dont la machine à états des statuts (§8), l’attribution du numéro de ticket et le déclenchement des notifications. |
| **DAL** | dal/ | Data Access Layer : requêtes SQLAlchemy vers PostgreSQL et accès au stockage des pièces justificatives. |
| **Entités** | entities/ | Entités du modèle de données (§9) : Etudiant, PersonnelAdministratif, TypeDemande, Demande, HistoriqueStatut, PieceJustificative, Notification. |

Une requête traverse les couches dans cet ordre : API, BLL, DAL, base de données. Une couche ne dépend que de celles situées en dessous d’elle ; ce sens est vérifié par pytest tests/unit/test\_architecture.py. Un dossier core/ regroupe la configuration, la sécurité (jetons JWT, hachage des mots de passe) et les utilitaires communs. Les quatre modules métier se retrouvent dans chaque couche sous forme de fichiers distincts : le back-end reste une seule unité déployable.

Pour FDS Admin, la seule règle métier complexe est la machine à états des statuts. La placer dans la BLL la sépare des routes HTTP : elle se teste sans serveur web et ne change pas si l’interface évolue.

### Front-end : Feature-Sliced Design

Le front-end React est découpé en six couches, de la plus globale à la plus générale :

| **Couche** | **Contenu dans FDS Admin** |
| --- | --- |
| **app** | Initialisation de l’application, routage et fournisseurs globaux. |
| **pages** | Écrans complets : connexion, soumission, suivi, traitement, tableau de bord. |
| **widgets** | Blocs d’interface autonomes : liste des demandes, frise des statuts. |
| **features** | Actions de l’utilisateur : se connecter, soumettre une demande, changer un statut. |
| **entities** | Objets métier côté interface : demande, utilisateur, type de demande. |
| **shared** | Composants et utilitaires réutilisables : boutons, client d’API, formatage. |

Une couche n’importe que depuis celles situées en dessous d’elle, deux slices d’une même couche ne dépendent pas l’une de l’autre, et chaque slice s’expose uniquement par son index.ts. Ces règles sont vérifiées par npx steiger src.

## 10.3 Style d’API : REST

**Décision.** L’interface web et le back-end communiquent par une API REST au format JSON, sous le préfixe /api.

**Justification.** Les données sont organisées autour de ressources (demandes, types de demande, statistiques) et de transitions d’état, ce qui correspond naturellement aux verbes et aux codes de statut HTTP. Le choix de FastAPI renforce cet argument :

- FastAPI **génère automatiquement la documentation OpenAPI** (Swagger UI) à partir des routes et des schémas Pydantic : le contrat d’API reste synchronisé avec le code.
- Les schémas Pydantic **valident les entrées et sérialisent les sorties** ; une requête invalide reçoit un code 422 sans code supplémentaire.
- Le nombre limité d’écrans (trois rôles, vues bien définies) ne justifie pas la flexibilité de requêtage de GraphQL (ADR-003).

Les codes de statut suivent les conventions HTTP : 201 Created à la création, 401 et 403 pour l’accès, 404 pour une ressource introuvable, 409 Conflict pour une transition de statut interdite (§8) et 422 pour des données invalides. La liste complète des routes est publiée par la documentation OpenAPI que FastAPI génère.

# 11. Choix technologiques

L’architecture étant définie (§10), cette section choisit et justifie les technologies qui la réalisent, puis traite les exigences transverses : sécurité, performance, accessibilité. Les décisions structurantes sont consignées sous forme d’ADR (Architecture Decision Records) au §11.6.

## 11.1 Stack technique

| **Couche** | **Technologie** | **Justification** |
| --- | --- | --- |
| **Frontend** | React (Vite) + TailwindCSS | Composants réutilisables, écosystème mature, cohérent avec les maquettes ; organisation en Feature-Sliced Design (§10.2). |
| **Backend / API** | Python + FastAPI (serveur Uvicorn) | Validation et documentation OpenAPI intégrées, support asynchrone, framework qui laisse libre l’organisation du code en couches (ADR-004). |
| **Validation** | Pydantic | Schémas typés pour les entrées et les sorties de l’API ; rejet automatique des données invalides. |
| **Base de données** | PostgreSQL | Relationnelle et transactionnelle (ACID), adaptée à un modèle normalisé avec contraintes FK et CHECK. |
| **ORM et migrations** | SQLAlchemy 2 + Alembic | Requêtes paramétrées (limite l’injection SQL) et migrations versionnées. SQLAlchemy est confiné à la couche DAL. |
| **Authentification** | JWT + bcrypt | Jetons sans état, simples pour trois rôles ; bcrypt pour le hachage des mots de passe (caractéristiques au §11.2). |
| **Stockage de fichiers** | Système de fichiers local (développement) / stockage objet externe (production) | Sépare le contenu binaire de la base relationnelle. Le disque des hébergeurs de l’API n’est pas persistant : les pièces justificatives sont donc stockées dans un stockage objet (par exemple Supabase Storage). Chaque pièce est limitée à 4 Mo. |
| **Notifications** | SMTP, envoi en tâche d’arrière-plan FastAPI | Suffisant pour le MUST HAVE « notifications de base par e-mail ». L’API étant un service persistant, l’e-mail est envoyé après la réponse : l’étudiant n’attend pas le serveur de messagerie. Un échec d’envoi est journalisé et n’annule pas l’opération. |
| **Tests** | pytest + client de test FastAPI | Tests de la BLL sans serveur web, test d’architecture des couches, tests d’API de bout en bout. |
| **Hébergement (MVP)** | Frontend sur Vercel ; API FastAPI sur Render, Railway ou Fly ; PostgreSQL managé (Neon ou Supabase) | Un hébergeur adapté à chaque composant, avec une offre gratuite suffisante pour le MVP. Le frontend est publié automatiquement par Vercel à chaque mise à jour du dépôt Git ; l’API, une seule unité de déploiement (monolithe modulaire), tourne comme un service persistant ; la base est managée, sans serveur à administrer. |

## 11.2 Sécurité

### Checklist OWASP Top 10:2025

La checklist suit l’OWASP Top 10 dans sa version 2025 (owasp.org/Top10/2025/). Pour chaque catégorie, la mesure prévue dans FDS Admin est indiquée.

| **Catégorie** | **Mesure dans FDS Admin** |
| --- | --- |
| **A01:2025 — Broken Access Control** | Chaque route vérifie le rôle (dépendance FastAPI d’autorisation). Un étudiant n’accède qu’à ses propres demandes : le filtrage par id\_etudiant se fait côté serveur, jamais côté client. Seul le personnel peut changer un statut. |
| **A02:2025 — Security Misconfiguration** | Aucune trace d’erreur exposée en production ; en-têtes de sécurité (HSTS, X-Content-Type-Options, CSP) ; CORS restrictif (origines listées explicitement) ; secrets en variables d’environnement ; documentation /docs désactivée ou protégée en production. |
| **A03:2025 — Software Supply Chain Failures** | Dépendances figées par un fichier de verrouillage et vérifiées régulièrement (pip-audit, npm audit) ; mises à jour planifiées ; paquets issus des registres officiels uniquement. |
| **A04:2025 — Cryptographic Failures** | Mots de passe hachés avec bcrypt ; HTTPS (TLS) obligatoire ; jetons JWT signés avec une clé secrète forte et à durée de vie limitée ; aucune donnée sensible dans les jetons ni dans le dépôt de code. |
| **A05:2025 — Injection** | Requêtes paramétrées via SQLAlchemy, aucune concaténation de chaînes SQL ; entrées validées par Pydantic ; échappement par défaut côté React ; le nom d’un fichier téléversé n’est jamais utilisé comme chemin. |
| **A06:2025 — Insecure Design** | Transitions de statut modélisées en machine à états dans la BLL (doublée d’une contrainte CHECK en base) ; type et taille des fichiers contrôlés (PDF/JPG, 4 Mo maximum) ; moindre privilège par rôle. |
| **A07:2025 — Authentication Failures** | Jeton d’accès court et jeton de renouvellement avec rotation (voir le tableau ci-dessous) ; blocage temporaire après des échecs de connexion répétés ; mots de passe soumis à des règles de complexité minimale. |
| **A08:2025 — Software or Data Integrity Failures** | Fichiers téléversés validés (type réel) et jamais exécutés ; historique des statuts en ajout seul, qui garantit l’intégrité de la traçabilité ; migrations Alembic versionnées et relues. |
| **A09:2025 — Security Logging & Alerting Failures** | Journalisation structurée des connexions (réussies et échouées), des changements de statut (auteur, date) et des refus d’accès (403) ; aucune donnée sensible dans les journaux ; alerte en cas d’échecs de connexion répétés. |
| **A10:2025 — Mishandling of Exceptional Conditions** | Gestionnaire d’exceptions global renvoyant des erreurs normalisées, sans détail interne ; transactions atomiques (annulation complète en cas d’erreur) ; un échec d’envoi d’e-mail n’annule pas le changement de statut (l’échec est journalisé) ; en cas de doute, l’accès est refusé. |

### Jetons JWT : caractéristiques

| **Caractéristique** | **Valeur ou règle** |
| --- | --- |
| **Jeton d’accès** | JWT signé (HS256, clé secrète d’au moins 256 bits en variable d’environnement). **Expiration : 15 minutes.** Transmis dans l’en-tête Authorization: Bearer, conservé en mémoire côté client. |
| **Jeton de renouvellement (refresh)** | **Expiration : 7 jours.** Stocké côté client dans un cookie HttpOnly, Secure, SameSite=Strict. Conservé côté serveur sous forme hachée. |
| **Rotation** | À chaque renouvellement, un nouveau jeton de renouvellement est émis et l’ancien devient invalide. La réutilisation d’un ancien jeton révoque toute la chaîne de jetons de l’utilisateur. |
| **Révocation** | À la déconnexion, le jeton de renouvellement est révoqué côté serveur. Le jeton d’accès, de courte durée, expire de lui-même. |
| **Contenu (claims)** | sub (identifiant), role, iat, exp, jti. Aucune donnée personnelle sensible. |
| **Algorithme** | HS256 suffit pour un back-end unique (monolithe modulaire) ; RS256 serait envisagé si plusieurs services devaient vérifier les jetons. |
| **Erreurs** | 401 si le jeton est absent, invalide ou expiré ; 403 si le rôle est insuffisant. |

## 11.3 Performance

- **Pagination obligatoire** sur les listes de demandes consultées par les agents et les responsables (20 par défaut, 100 au maximum).
- **Statistiques du tableau de bord** calculées par des requêtes SQL agrégées (COUNT, GROUP BY) plutôt que recalculées dans l’application.
- **Chargement des relations maîtrisé** (par exemple selectinload de SQLAlchemy) pour éviter les requêtes répétées (problème N+1).
- **Envoi des e-mails en arrière-plan** : l’étudiant n’attend pas le serveur de messagerie, et un échec d’envoi n’affecte pas la réponse.
- **Index** sur les colonnes les plus consultées (§11.4).

**Objectif indicatif :** 95 % des réponses en moins de 500 ms. Aucun cache applicatif n’est prévu pour cette version : le volume attendu ne le justifie pas, et il pourra être ajouté si des mesures montrent un besoin.

## 11.4 Colonnes à indexer

| **Colonne** | **Usage** |
| --- | --- |
| Demande.id\_etudiant | Accélère « mes demandes ». |
| Demande.statut | Filtrage par statut et tableau de bord. |
| Demande.id\_agent | Charge de travail par agent. |
| Demande.numero\_ticket (unique) | Recherche rapide par ticket. |
| HistoriqueStatut.id\_demande | Reconstruction de l’historique d’une demande. |

## 11.5 Accessibilité

**Cible : WCAG 2.2, niveau AA** (W3C).

- Contraste texte/fond d’au moins 4,5:1 (les bleus de la charte respectent ce ratio sur fond blanc).
- Navigation complète au clavier, ordre de tabulation logique, focus toujours visible.
- Libellés explicites associés à chaque champ (jamais un texte d’exemple seul tenant lieu de libellé).
- Statuts toujours accompagnés d’un texte, jamais la couleur seule (daltonisme, lecteurs d’écran).
- Messages d’erreur explicites, associés au champ concerné (aria-describedby).
- Cibles tactiles d’au moins 24 × 24 px et formulaire de connexion compatible avec les gestionnaires de mots de passe (critères propres à WCAG 2.2).

## 11.6 Architecture Decision Records (ADR)

Les décisions structurantes sont consignées ci-dessous. Chaque ADR indique son statut, son niveau de décision, son contexte, la décision prise et ses conséquences.

### ADR-001 — Monolithe modulaire plutôt que microservices

|  |  |
| --- | --- |
| **Statut** | Acceptée |
| **Niveau** | Architecture du système (déploiement du tier application, §10.1) |
| **Contexte** | Équipe étudiante réduite, délai court, périmètre fonctionnel limité pour la première version (§4), et besoin d’un déploiement le plus simple possible : une seule unité à publier sur l’hébergeur de l’API (§11.1). |
| **Décision** | Le tier application est un monolithe modulaire FastAPI : une seule unité déployable, découpée en quatre modules métier (Authentification, Demandes, Notifications, Statistiques). Les microservices, qui répartiraient ces modules en services déployés séparément, sont écartés pour cette première version ; l’organisation du code en couches relève de l’ADR-002. |
| **Conséquences** | + Déploiement, tests et débogage simplifiés pour une petite équipe : une seule unité à publier.  + Découpage clair en modules métier, visible dans les fichiers de chaque couche.  + Cohérence transactionnelle simple (une seule base de données).  − Pas de mise à l’échelle indépendante par fonctionnalité (acceptable pour le périmètre actuel).  − Une migration future vers des microservices demanderait un découpage explicite, déjà préparé par les modules métier. |

### ADR-002 — Quatre couches côté back-end, Feature-Sliced Design côté front-end

|  |  |
| --- | --- |
| **Statut** | Acceptée |
| **Niveau** | Architecture de l’application (organisation du code, §10.2) |
| **Contexte** | La seule règle métier complexe est la machine à états des statuts. Elle doit rester séparée des routes HTTP et de l’accès à la base pour pouvoir être testée isolément, et le sens des dépendances doit pouvoir être contrôlé automatiquement. |
| **Décision** | Organiser le back-end en quatre couches (entities, DAL, BLL, API) et le front-end selon Feature-Sliced Design (app, pages, widgets, features, entities, shared). Les modules métier se retrouvent dans chaque couche. |
| **Conséquences** | + Règles métier regroupées dans la BLL, testables sans serveur web.  + Sens des dépendances contrôlé automatiquement : test\_architecture.py pour le back-end, steiger pour le front-end.  + Organisation connue de toute l’équipe, ce qui facilite la prise en main du code.  − Un peu de code de passage entre les couches, même pour une simple lecture de liste. |

### ADR-003 — REST plutôt que GraphQL

|  |  |
| --- | --- |
| **Statut** | Acceptée |
| **Niveau** | Interface entre le client et le back-end (§10.3) |
| **Contexte** | Trois rôles consomment un nombre limité de vues bien définies, construites sur des ressources clairement identifiables. |
| **Décision** | Exposer l’API sous forme de ressources REST plutôt que par un schéma GraphQL unique. |
| **Conséquences** | + Contrat d’API documenté automatiquement (OpenAPI) par FastAPI ; codes de statut HTTP standard.  + Mise en œuvre plus simple et plus rapide à maîtriser pour l’équipe.  − Risque de sur-récupération (over-fetching) de données : il reste minime au regard de la complexité qu’ajouterait GraphQL (schéma, résolveurs, requêtes coûteuses à contrôler). Pour le tableau de bord, un point d’accès d’agrégation dédié (GET /api/statistiques/dashboard) suffit. |

### ADR-004 — FastAPI comme framework back-end

|  |  |
| --- | --- |
| **Statut** | Acceptée |
| **Niveau** | Choix technologique (tier application) |
| **Contexte** | Le back-end doit exposer une API REST documentée, valider ses entrées et s’intégrer à une organisation du code en quatre couches. |
| **Décision** | Utiliser Python avec FastAPI. Alternatives écartées : Django (framework complet qui impose sa propre organisation du code, centrée sur l’ORM) et Flask (plus minimal, mais sans validation ni documentation intégrées). |
| **Conséquences** | + Validation (Pydantic) et documentation OpenAPI intégrées, code asynchrone possible.  + Framework léger, qui n’impose pas l’organisation du code.  − Pas d’interface d’administration fournie : les écrans des agents et des responsables sont de toute façon développés sur mesure. |

# Conclusion

Ce cahier des charges part d’un problème vécu, le manque de suivi des demandes administratives, et en déduit pas à pas la solution FDS Admin : des personas et d’un entretien aux JTBD, du périmètre MoSCoW au squelette ambulant, du comportement (cas d’utilisation, séquences, statuts) aux données, puis à l’architecture et aux technologies. Chaque décision technique renvoie à un besoin identifié. Le résultat final reste volontairement retiré physiquement au secrétariat : l’application rend ce parcours visible et traçable sans le remplacer.

**Points de vigilance**

- L’hypothèse (§3.5) suppose un comptage de référence des demandes d’information **avant** la mise en service ; sans lui, la réduction de 50 % ne pourra pas être vérifiée.
- Le retrait physique du document (WON’T HAVE, §4) pourra être réexaminé à la lumière des retours des utilisateurs.

# Annexe A — Maquettes UI/UX

Cinq écrans couvrent le parcours complet : la connexion, la soumission, le suivi et le résultat côté étudiant, le traitement côté agent et la supervision côté responsable. Chaque maquette est présentée sur sa propre page, selon la charte bleue de FDS Admin. Les données affichées sont fictives.

## A.1 Écran de connexion

Point d’entrée commun aux trois profils : le rôle de l’utilisateur détermine l’espace affiché après la connexion (§11.2).

![Maquette de l’écran de connexion](images/image-08.png)

Figure 8 — Écran de connexion FDS Admin

**Ce que montre l’écran**

- Deux champs avec libellés explicites : adresse e-mail et mot de passe.
- Un bouton principal unique, « Se connecter ».
- Un message de présentation rappelant les bénéfices pour l’étudiant : ticket, statut, e-mails.

## A.2 Soumission d’une demande (étudiant)

Écran de la story US1 : l’étudiant choisit le type de document et joint les pièces justificatives.

![Maquette du formulaire de soumission](images/image-09.png)

Figure 9 — Formulaire de soumission d’une demande

**Ce que montre l’écran**

- Le délai standard du type choisi est affiché (donnée de TypeDemande).
- La liste des pièces requises est visible à côté du formulaire.
- Zone de dépôt de fichiers PDF ou JPG (4 Mo maximum) avec confirmation de chaque ajout.
- Après l’envoi, l’étudiant reçoit immédiatement son numéro de ticket.

## A.3 Suivi d’une demande et résultat (étudiant)

Écran des stories US2 et US5 côté étudiant : il montre où en est la demande et, lorsque le document est prêt, comment l’obtenir.

![Maquette de l’écran de suivi](images/image-10.png)

Figure 10 — Suivi d’une demande : statut « Prête », à retirer au secrétariat

**Ce que montre l’écran**

- Une frise des statuts : Soumise, Reçue, En traitement, Prête, Remise.
- Un message clair indique que le document est prêt et rappelle le numéro de ticket à présenter au secrétariat.
- L’historique des changements de statut, avec date et auteur.
- Aucun bouton de téléchargement : le résultat final est retiré physiquement (§4, WON’T HAVE).

## A.4 Traitement d’une demande (agent administratif)

Écran des stories US3 à US5 : l’agent parcourt la file des demandes, consulte une demande et la fait avancer ou la rejette.

![Maquette de l’écran de traitement](images/image-11.png)

Figure 11 — Traitement d’une demande par l’agent

**Ce que montre l’écran**

- La file est filtrable par statut ; la demande sélectionnée s’affiche à droite avec ses pièces justificatives.
- Les actions proposées dépendent du statut : « Accuser réception » pour une demande Soumise, « Démarrer le traitement » pour une demande Reçue, « Marquer comme prête » puis « Enregistrer la remise » ensuite.
- Le rejet exige un motif, qui sera communiqué à l’étudiant par e-mail.

## A.5 Tableau de bord (responsable administratif)

Écran de la story US6 : le responsable suit la performance du service et repère les blocages.

![Maquette du tableau de bord](images/image-12.png)

Figure 12 — Tableau de bord de supervision

**Ce que montre l’écran**

- Quatre indicateurs clés : demandes totales, demandes en cours, délai moyen, demandes rejetées.
- Répartition par statut, par type de document et par semaine.
- Liste des demandes en attente depuis plus de 5 jours, pour repérer les blocages.
