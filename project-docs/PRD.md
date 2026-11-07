---
created: 2026-09-08T17:38:40Z
updated: 2026-11-07T00:33:50Z
---

# PRD.md — FDS_ADMIN-UEH

**Répond à :** que construisons-nous, pour qui, pourquoi ?
**Dépend de :** rien — **c'est le premier document à remplir.** Le vocabulaire (`GLOSSARY.md`) se construit à partir de ce qui est décidé ici, et non l'inverse.

> **Statut : V1 (2026-11-05).** Rédigé section par section à partir des réponses de l'équipe et du cahier des charges du Projet 1. Les points « à confirmer » ont été tranchés par l'équipe le 2026-11-05.

**En une ligne** : l'application web qui permet à un étudiant de la Faculté des Sciences de soumettre une demande administrative et d'en suivre l'avancement sans se déplacer. **Pile technique** : voir `SOLUTION_DESIGN.md` §5. **Destination** : un MVP déployé en production, construit dans le cadre du cours GL-EN3-2026 (Projet 2, module M3), pour le service administratif réel de la FDS.

---

## 1. Énoncé du produit

> 1. En une ou deux phrases, que fait réellement ce produit, et pour qui est-il ?
> 2. Quel problème réel résout-il ? En résout-il plus d'un, distinct, pour plus d'un public distinct ?
> 3. Pourquoi a-t-il besoin d'exister maintenant, pour cette personne, plutôt que d'être résolu autrement ?

**Ce que fait le produit.** FDS Admin est une application web de suivi des demandes administratives de la Faculté des Sciences (UEH). L'étudiant y soumet sa demande (relevé de notes, attestation, certificat…) avec ses pièces, reçoit un numéro de ticket et suit son avancement jusqu'à la remise ; les agents administratifs traitent les demandes dans un espace dédié ; le responsable administratif suit l'activité du service.

**Le problème.** Personne ne sait, à un instant donné, où en est une demande. Ce manque de suivi touche trois publics :

| Public | Problème vécu aujourd'hui |
|---|---|
| **Étudiant** — *public principal* | Aucune visibilité après le dépôt : déplacements et relances répétés, délais imprévisibles, sans garantie d'avoir son document à temps |
| Agent administratif | Demandes reçues par plusieurs canaux à la fois (guichet, WhatsApp, e-mail) : dossiers difficiles à suivre, risque d'oubli, de retard ou de perte |
| Responsable administratif | Aucune donnée consolidée sur les volumes et les délais : les blocages ne se voient que lorsqu'un étudiant se plaint |

Le problème de l'étudiant prime : c'est lui que l'entretien utilisateur a vérifié, et c'est l'attente sans visibilité qui est le point le plus bas de son parcours. Les besoins de l'agent et du responsable découlent de la même cause et sont servis par le même suivi.

**Pourquoi maintenant, et pourquoi un outil dédié.** Le retard a un coût réel : dans l'entretien, l'étudiant a failli manquer une candidature à l'étranger (Campus France) et n'a obtenu son relevé à temps que grâce à l'intervention personnelle d'un professeur. Le résultat dépend aujourd'hui de relations, pas d'un processus fiable. Les canaux informels actuels (WhatsApp, e-mail) sont précisément la cause du désordre côté agent : ils ne donnent ni numéro de suivi, ni statut partagé, ni historique.

**Pourquoi pas un simple formulaire en ligne ou un affichage au secrétariat** *(décidé par l'équipe, 2026-11-05)* :
- **plus fiable** : chaque demande a un numéro de ticket, un statut et un historique enregistrés ; un formulaire seul s'arrête au dépôt et ne dit rien de la suite, un affichage oblige encore à se déplacer ;
- **centralisé** : toutes les demandes arrivent au même endroit, au lieu d'être dispersées entre guichet, WhatsApp et e-mail ;
- **accessible à tous, de partout** : il suffit de l'adresse web de l'application pour soumettre ou suivre une demande, sans se rendre au secrétariat.

## 2. Public

> 1. Qui va réellement utiliser ou croiser ceci, dans chacune de ses qualités distinctes — pas seulement l'utilisateur « principal » ?
> 2. Y a-t-il une logique derrière qui obtient l'accès et qui ne l'obtient pas ?
> 3. Quel public compte le plus si ses besoins entrent en conflit avec ceux d'un autre ?

**Qui utilise FDS Admin, et comment il obtient l'accès :**

| Public | Ce qu'il fait dans l'application | Comment il obtient son compte |
|---|---|---|
| **Étudiant** *(public principal)* | Soumet ses demandes, suit leur avancement, consulte son historique, télécharge le document final | **Inscription libre** : n'importe qui peut créer un compte |
| **Agent administratif** | Reçoit les demandes, vérifie les pièces (dont la carte d'étudiant), fait évoluer le statut ou rejette avec motif | **Compte fourni** — pas d'inscription possible |
| **Responsable administratif** | Supervise l'activité : volumes, statuts, délais, demandes bloquées | **Compte fourni** — pas d'inscription possible |

**La logique d'accès.** Créer un compte ne prouve pas qu'on est étudiant de la FDS : **c'est la carte d'étudiant, jointe obligatoirement à chaque demande, qui le prouve**, et c'est l'agent qui la vérifie au traitement. Une demande dont la carte n'est pas valable est rejetée avec ce motif. L'inscription reste donc ouverte pour ne pas bloquer l'étudiant, et le contrôle se fait là où l'administration le faisait déjà : à l'examen du dossier. Les comptes du personnel, eux, ne s'obtiennent jamais par l'application : ils donnent le pouvoir de changer le statut d'une demande.

**En cas de conflit, l'étudiant prime** (voir §1) : c'est son problème que le produit existe pour résoudre. Exemple concret : **un rejet sans motif est impossible.** L'agent dispose d'un champ « motif » obligatoire pour rejeter une demande, et l'étudiant voit ce motif dans le suivi de sa demande et dans l'e-mail de rejet — même si un rejet bref serait plus rapide pour l'agent.

## 3. Scénario idéal de bout en bout

> 1. Décrivez, étape par étape, la meilleure expérience possible d'une personne réelle, du premier contact jusqu'au résultat qu'elle voulait.
> 2. Que faut-il qui soit vrai à chaque étape pour que ce scénario se produise réellement ?
> 3. À quel endroit de ce parcours l'expérience se briserait-elle aujourd'hui si rien de plus n'était construit ?

**Le parcours idéal de Joas** — il doit fournir un relevé de notes pour une candidature, sous 7 jours :

1. Il **crée son compte** et se connecte.
2. Il **soumet sa demande** : type de document, pièces justificatives, **carte d'étudiant**. Il reçoit immédiatement un **numéro de ticket** ; statut **Soumise** (e-mail).
3. Un agent ouvre la demande : statut **Reçue** (e-mail).
4. L'agent **vérifie les pièces et la carte** :
   - si tout est valable → **En traitement** ;
   - sinon → **Rejetée**, avec un **motif obligatoire** saisi par l'agent ; Joas voit ce motif et le reçoit par e-mail, et peut déposer une nouvelle demande corrigée.
5. Le document est prêt : statut **Prête** (e-mail).
6. Joas **retire l'original au secrétariat** avec son numéro de ticket ; l'agent enregistre la **Remise**, qui clôt le dossier. Dès le statut **Prête**, il peut aussi **télécharger depuis la plateforme** le document que l'agent y a déposé (Should Have, voir §6).

**Décidé (2026-11-05) — les deux voies clôturent la demande.** La demande passe en **Remise** soit quand l'étudiant télécharge le document (automatiquement, au premier téléchargement), soit quand l'agent enregistre le retrait au secrétariat — selon ce qui arrive en premier. Une demande en Remise reste consultable, et le document reste téléchargeable.
7. À chaque instant, Joas voit le statut et l'historique de sa demande **sans se déplacer ni relancer personne**.

**Ce qui doit être vrai pour que ce parcours se produise** *(confirmé par l'équipe, 2026-11-05)* :
- les agents traitent **toutes** les demandes dans l'application, et non plus par WhatsApp ou au guichet — sinon les statuts ne bougent pas et le suivi ment ;
- les e-mails partent à chaque changement de statut prévu et arrivent réellement ;
- l'étudiant peut joindre une image lisible de sa carte d'étudiant ;
- **soumettre une demande ne prend que quelques minutes** à l'étudiant (cible chiffrée : `NFR.md` § Accessibilité) ;
- **traiter une demande ne prend que quelques minutes** à l'agent : ouvrir le dossier, vérifier la carte et les pièces, changer le statut ;
- le personnel administratif a une **vue globale de l'évolution** des demandes (tableau de bord : volumes, statuts, délais).

**Où le parcours se brise aujourd'hui** : pendant **l'attente entre le dépôt et le retrait**. L'étudiant ne sait ni où en est sa demande ni quand elle sera prête ; c'est le point le plus bas de son parcours (cahier des charges, Customer Journey Map) et c'est ce que le produit existe pour supprimer.
## 4. Tâches à accomplir (Jobs to Be Done)

> 1. Qu'est-ce que l'utilisateur essaie d'accomplir, indépendamment de toute fonctionnalité que vous pourriez construire ?
> 2. Pour chaque tâche, que fait l'utilisateur aujourd'hui sans ce produit ?
> 3. Quelle tâche, si elle reste non résolue, rend le produit entier sans objet ?

| Persona | Job to Be Done | Ce qu'il fait aujourd'hui, sans FDS Admin |
|---|---|---|
| **Étudiant** *(principal)* | *Quand je dois obtenir un document administratif (relevé de notes, attestation, certificat), je veux pouvoir soumettre ma demande facilement et suivre son avancement en temps réel, afin d'éviter les déplacements répétés et l'incertitude sur l'état de mon dossier.* | Se déplace au secrétariat, relance plusieurs personnes, passe par WhatsApp ou e-mail ; obtient parfois son document grâce à l'intervention d'un professeur |
| **Agent administratif** | *Quand je reçois en même temps les demandes de nombreux étudiants, je veux voir clairement ce qui reste à faire pour chacune, afin de traiter chaque dossier correctement et dans les délais, sans rien oublier.* | Reçoit les demandes par plusieurs canaux à la fois et suit les dossiers de mémoire ou à la main |
| **Responsable administratif** | *Quand je dois rendre compte de la performance du service, je veux voir en un coup d'œil les volumes, les délais et les demandes bloquées, afin de corriger rapidement les retards.* | N'a aucune donnée consolidée ; découvre les blocages quand un étudiant se plaint |

**Le job qui, non résolu, rend le produit sans objet : celui de l'étudiant — suivre sa demande sans se déplacer.** Il dépend directement de celui de l'agent : si l'agent ne met pas les statuts à jour dans l'application, l'étudiant suit une information fausse, et le suivi ne vaut plus rien.

## 5. Expérience produit par paliers *(Conditionnelle — à sauter s'il n'y a qu'un seul palier d'accès ou de capacité)*

> 1. Ce produit a-t-il plus d'un palier d'accès ou de capacité ? Combien, concrètement ?
> 2. Que peut voir ou faire chaque palier que celui du dessous ne peut pas ?
> 3. Une frontière de palier relève-t-elle ici de la confiance et de la sécurité, ou simplement de la richesse fonctionnelle ?

**Applicable : quatre niveaux d'accès** — mais ce ne sont pas des paliers empilés. L'agent et le responsable ont des rôles **différents**, pas un rôle « supérieur » à l'autre.

| Rôle | Voit | Peut faire |
|---|---|---|
| **Visiteur** (non connecté) | Écrans de connexion et d'inscription | Créer un compte étudiant, se connecter |
| **Étudiant** | **Uniquement ses propres demandes** : statut, historique, motif de rejet | Soumettre une demande (avec carte d'étudiant), suivre, télécharger son document final |
| **Agent administratif** | Les demandes de tous les étudiants, avec leurs pièces et leur carte ; le tableau de bord | Faire évoluer le statut, rejeter avec motif obligatoire, déposer le document final, enregistrer la remise |
| **Responsable administratif** | Le tableau de bord : volumes, délais, demandes bloquées | Gérer la liste des types de documents (§6). **Il ne traite aucune demande** : sur les demandes, il est en lecture seule |

**Ce que protègent les frontières :**
- **Étudiant → agent : sécurité.** L'agent change le statut des demandes et voit les données personnelles et la carte d'étudiant des autres. C'est pourquoi ce compte n'est jamais obtenu par inscription (§2).
- **Étudiant ↔ étudiant : confidentialité.** Un étudiant ne voit jamais la demande d'un autre.
- **Agent ↔ responsable : séparation des rôles.** Le responsable observe, l'agent agit ; le responsable ne peut pas modifier une demande. Le tableau de bord est partagé par les deux. Seul le responsable configure le service (types de documents).

## 6. Ce que le produit peut faire

> 1. Listez les capacités concrètes qu'un utilisateur peut invoquer, une par ligne, avec des verbes simples.
> 2. Pour chaque capacité, qu'est-ce qui la déclenche, et quelle en est la sortie réelle ?
> 3. Y a-t-il une capacité que tout le monde supposera existante mais qui n'est en fait pas prévue ? Énoncez-la explicitement comme hors périmètre dès maintenant.

**Décidé (2026-11-05) — téléchargement du document final : Should Have.** L'étudiant peut télécharger depuis la plateforme le document final que l'agent a déposé. Le cahier des charges v1.1 le classait en Won't Have (retrait physique uniquement), mais le périmètre contractuel du Projet 2 pour M3 (consignes du professeur, Partie 3, Neural Squad) le place en Should Have, et ce périmètre fait foi. Le retrait au secrétariat reste possible (statut « Remise »).

**Le périmètre à livrer** — Must + Should + Could (consignes du Projet 2 : seul le Won't Have est hors périmètre, §13) :

| # | Capacité | Qui | Déclencheur → résultat | Priorité |
|---|---|---|---|---|
| 1 | Créer un compte, se connecter, se déconnecter | Visiteur / tous | Formulaire → compte créé, session ouverte | Must |
| 2 | Récupérer son mot de passe oublié | Tous | « Mot de passe oublié » → e-mail avec lien de réinitialisation | Must |
| 3 | Soumettre une demande : type de document, pièces, **carte d'étudiant obligatoire** | Étudiant | « Soumettre » → numéro de ticket unique, statut Soumise | Must |
| 4 | **Modifier** sa demande | Étudiant | Tant qu'elle est **Soumise** → demande mise à jour, modification tracée dans l'historique | Must |
| 5 | **Annuler** sa demande | Étudiant | Tant qu'elle est **Soumise** → demande annulée, plus traitée | Must |
| 6 | Suivre une demande : statut, historique, motif de rejet | Étudiant | Ouvre la demande → état courant et toutes les transitions datées | Must |
| 7 | Consulter l'historique de ses demandes | Étudiant | « Mes demandes » → liste de toutes ses demandes | Must |
| 8 | Faire avancer une demande : Reçue → En traitement → Prête | Agent | Bouton de statut → transition enregistrée dans l'historique ; toute transition hors de la machine à états est refusée | Must |
| 9 | Rejeter une demande, **motif obligatoire** | Agent | Motif saisi (depuis Reçue **ou En traitement** — décidé le 2026-11-06, `epic-003-refinement.md` Q2) → statut Rejetée, motif visible par l'étudiant | Must |
| 10 | Enregistrer la remise de l'original | Agent | « Remise » (depuis Prête) → dossier clôturé | Must |
| 11 | Notifier l'étudiant par e-mail aux changements de statut | Système | Transition → e-mail | Must |
| 12 | E-mails enrichis | Système | Transition → e-mail qui ajoute à la notification de base : **un lien direct vers la demande**, et **le détail utile au statut** (Rejetée : le motif et un lien pour refaire une demande ; Prête : quoi apporter au secrétariat — ticket, carte — et le lien de téléchargement) | Should |
| 13 | Tableau de bord : volumes, répartition par statut, délais, demandes bloquées | Agent, responsable | Ouvre le tableau → indicateurs | Should |
| 14 | Filtrer et rechercher les demandes | Agent | Critères (statut, type, étudiant, dates, ticket) → liste filtrée | Should |
| 15 | Délai de traitement : **expiration automatique** | Système | Une demande restée **Soumise** au-delà du délai de son type de document, sans qu'aucun agent l'ait prise en charge, passe automatiquement au statut **Expirée** (état final) → e-mail à l'étudiant. Le délai vaut **8 jours par défaut** pour chaque type ; le responsable peut le modifier type par type. Une demande déjà Reçue n'expire jamais | Should |
| 16 | Déposer le document final / le télécharger | Agent → étudiant | Dépôt (à Prête) → téléchargement par l'étudiant ; l'agent enregistre la Remise (capacité 10) : télécharger ne vaut pas Remise | Should |
| 17 | **Gérer les types de documents** : ajouter, modifier, désactiver | Responsable | Formulaire → la liste proposée à la soumission change | Should |
| 18 | Statistiques avancées et rapports | Responsable | Filtres **par période (dates) et par type de document** → statistiques : nombre de demandes, répartition par statut, délai moyen, demandes en retard | Could |
| 19 | Échanger par messages sur une demande | Étudiant ↔ agent | Message sur une demande → fil de discussion | Could |
| 20 | Évaluer sa satisfaction après traitement | Étudiant | Après la Remise → note et commentaire (mesure l'hypothèse du cahier des charges) | Could |
| 21 | Archiver les demandes anciennes | Système ; tous (consultation) | Une demande clôturée (Remise, Rejetée, Annulée, Expirée) depuis **plus de 6 mois** est archivée automatiquement → elle sort des listes courantes et reste consultable dans un onglet « Archives » | Could |

**Capacités qu'on pourrait supposer, et ce qui est décidé :**
- **Modifier ou annuler une demande** : oui, mais **seulement tant qu'elle est Soumise**. Dès qu'un agent l'a reçue, l'étudiant ne peut plus la changer ; après un rejet, il dépose une nouvelle demande.
- **Mot de passe oublié** : oui, par e-mail.
- **Types de documents** : la liste n'est pas figée dans le code ; le responsable la gère.
- **Relevé de notes : l'année est obligatoire.** L'étudiant choisit l'année d'études concernée dans une liste fermée (voir `GLOSSARY.md`, « Année d'études ») ; une demande de relevé sans année est refusée.
- **Un seul certificat est délivré par la Faculté : le Certificat MPC-II.** Aucun autre certificat ne peut être demandé.
- **Statuts d'une demande** : Soumise, Reçue, En traitement, Prête, Remise, Rejetée — plus **Annulée** (par l'étudiant, depuis Soumise) et **Expirée** (automatiquement, à la fin du délai de son type — 8 jours par défaut — si la demande est toujours Soumise).
- **Après une expiration**, comme après un rejet, l'étudiant dépose une nouvelle demande.
- **Décidé (2026-11-05) — les pièces sont supprimées dès que la demande est terminée.** Dès qu'une demande atteint un **statut final** — **Remise, Rejetée, Annulée ou Expirée** — ses fichiers de **pièces justificatives** et de **carte d'étudiant** sont **supprimés automatiquement** du stockage. La demande, son historique, le motif de rejet éventuel et le document final restent consultables ; seule la trace « pièce supprimée le … » subsiste à la place des fichiers. Après un rejet ou une expiration, l'étudiant joint donc de nouveau sa carte à sa nouvelle demande.

## 7. Ce que le produit ne doit jamais faire

> 1. Qu'est-ce qui serait activement nuisible, gênant ou dangereux si ce produit le faisait, ne serait-ce qu'une fois ?
> 2. Y a-t-il des sujets, des données ou des actions qui doivent toujours être redirigés vers un humain plutôt que traités automatiquement ?
> 3. Quel est le pire détournement plausible, et ce document dit-il ce qui se passe si quelqu'un l'essaie ?

**Interdits absolus** — chacun est une règle vérifiée côté serveur, pas seulement masquée dans l'interface :

- **Montrer à un étudiant ce qui appartient à un autre** : demande, pièces, carte d'étudiant, document final.
- **Laisser un étudiant ou le responsable changer le statut d'une demande.** Seul l'agent fait avancer une demande (exceptions bornées : l'étudiant annule ou modifie la sienne tant qu'elle est Soumise ; le système l'expire ; son téléchargement la passe en Remise — §6).
- **Rejeter sans motif.**
- **Effacer ou réécrire l'historique d'une demande.** Chaque transition est ajoutée, jamais modifiée ni supprimée.
- **Accepter une transition hors de la machine à états** (par exemple Prête → Reçue) ou une demande sans carte d'étudiant, ou un relevé de notes sans année.
- **Envoyer un e-mail ou un document à quelqu'un d'autre que l'étudiant concerné.**

**Ce qui reste toujours une décision humaine** : la vérification de la carte et des pièces, et donc le rejet, sont toujours faits par un agent ; le système ne rejette jamais une demande de lui-même. L'expiration automatique n'est pas un jugement sur le dossier : elle constate seulement que personne ne l'a pris en charge dans le délai.

**Le pire détournement plausible** : quelqu'un crée un compte au nom d'un autre étudiant pour obtenir son relevé de notes. Défense : la carte d'étudiant jointe à chaque demande, vérifiée par l'agent avant toute prise en charge — sans elle, la demande est rejetée. Au guichet, l'original n'est remis que sur présentation du ticket et de la carte. Le téléchargement ne repasse pas par ce contrôle : il repose entièrement sur la vérification de la carte à la réception de la demande.

## 8. Voix et persona *(Conditionnelle — à sauter s'il n'y a aucune composante conversationnelle ou de voix de marque)*

> 1. Ce produit « parle »-t-il directement à quelqu'un — conversation, notifications, texte généré ? Si non, cette section ne s'applique pas.
> 2. Si oui, de qui est-ce la voix : celle d'une entreprise, d'un persona, la vôtre ?
> 3. Quel ton sonnerait faux pour ce produit, même en étant factuellement exact ?

**Non applicable** : le produit n'a ni conversation ni voix de marque ; il ne s'exprime que par ses messages d'écran et ses e-mails. Ton : administratif, sobre, vouvoyé.

## 9. Modèle d'accès

> 1. Comment passe-t-on de « aucun accès » à « a l'accès » ? Qui l'approuve, si quelqu'un l'approuve ?
> 2. Qu'est-ce qui est stocké sur qui a l'accès, et qui peut le révoquer ?
> 3. Y a-t-il une différence entre « connecté » et « assez de confiance pour tout voir » ?

| Compte | Qui le crée | Comment l'accès est retiré |
|---|---|---|
| **Étudiant** | L'étudiant lui-même, par inscription libre (§2) | — |
| **Agent administratif** | **L'administrateur du système** — la personne qui gère l'installation technique, hors de l'application | L'administrateur du système **change son mot de passe** quand l'agent quitte le service |
| **Responsable administratif** | **L'administrateur du système** | Idem |

L'administrateur du système n'est pas un rôle de l'application : il n'a pas d'écran dans FDS Admin et crée ces comptes directement (script ou base de données). Aucun écran de l'application ne permet de créer un compte d'agent ou de responsable.

**Ce qui est stocké sur chaque compte** : nom, prénom, adresse e-mail (identifiant de connexion et destinataire des notifications), mot de passe **haché** (jamais en clair), rôle — et, pour un étudiant, son **matricule** (le code d'étudiant inscrit sur sa carte), saisi à l'inscription, que l'agent compare à la carte jointe à la demande.

**Connecté ne veut pas dire tout voir** : une fois connecté, chacun n'accède qu'à ce que son rôle permet (§5), et chaque requête est vérifiée côté serveur.

## 10. Observabilité

> 1. Une fois en service, quelle est la première question à laquelle vous voudrez une réponse sur l'usage réel ?
> 2. De quoi auriez-vous besoin d'être alerté rapidement si quelque chose commençait à mal tourner ?
> 3. Qui regarde ces données, et à quelle fréquence ?

**La première question : les demandes sont-elles traitées à temps ?** Elle se lit dans trois chiffres : le nombre de demandes par statut, le délai moyen entre la soumission et « Prête », et le nombre de demandes **expirées** (chacune signale qu'aucun agent n'a réagi dans le délai).

**Ce qui doit alerter vite :**
- **un e-mail qui ne part pas** — l'étudiant croit alors que rien ne bouge, ce qui détruit le suivi ;
- **une hausse des demandes expirées** ;
- **des erreurs serveur** ou une application inaccessible.

**Qui regarde, et quand :**
| Qui | Quoi | Fréquence |
|---|---|---|
| Responsable et agents | Le tableau de bord (§6) | Chaque jour |
| Équipe technique | Les journaux du serveur API (échecs d'envoi d'e-mail, erreurs) | Quand un problème est signalé |

## 11. Critères de succès

> 1. Comment saurez-vous, concrètement, que ce produit fonctionne comme prévu ?
> 2. Le succès se mesure-t-il à l'usage, à un résultat pour l'utilisateur, ou à votre propre jugement ?
> 3. Quelle est la plus petite version du « succès » qui vaudrait quand même d'avoir été livrée ?

**Le succès se mesure au résultat pour l'étudiant**, pas à l'usage. Il reprend l'hypothèse du cahier des charges :

| Indicateur | Avant | Cible après mise en service | Mesure |
|---|---|---|---|
| Étudiants satisfaits du suivi de leurs demandes | Non mesuré | **≥ 80 %** | Évaluation de satisfaction après traitement, dans l'application (§6, capacité 20) |
| Demandes d'information adressées au secrétariat | Valeur de référence relevée avant la mise en service | **Baisse d'au moins 50 %** | Comptage sur une durée identique, avant et après |

**La plus petite version du succès qui vaut d'être livrée** : un étudiant soumet une demande et la suit jusqu'à la remise **sans se déplacer une seule fois pour s'informer** — et, en production, les cas d'erreur fonctionnent aussi : rejet avec motif, annulation, expiration, refus d'accès.

**Pour le cours** : le périmètre Must + Should + Could (§6) est livré et accessible en production.

## 12. Critères d'échec et bloquants de mise en service

> 1. Que faut-il qui soit vrai avant que ceci soit autorisé à passer en service, de façon non négociable ?
> 2. Qu'est-ce qui vous ferait le retirer après le lancement ?
> 3. Y a-t-il ici une différence entre « pas encore parfait » et « réellement bloquant » ?

**Bloquants de mise en service — non négociables :**
- **aucune fuite entre étudiants** : un étudiant ne peut jamais voir la demande, les pièces ou la carte d'un autre ;
- **la machine à états est respectée** : toute transition interdite est refusée, et le responsable ne peut modifier aucune demande ;
- **les e-mails partent réellement** en production ;
- **les mots de passe sont hachés**, et les comptes d'agent et de responsable existent dès le déploiement ;
- **les contrôles d'architecture passent** : `pytest tests/unit/test_architecture.py` et `npx steiger`.

**Ce qui ferait retirer l'application après le lancement** : une **fuite de données personnelles** (carte d'étudiant, relevé de notes), ou un **historique corrompu** — un statut qui change sans trace.

**Bloquant ou simplement imparfait :**
- **bloquant** : tout ce qui touche à la **sécurité**, à **l'exactitude du statut** ou à **l'envoi des e-mails** — si l'information affichée est fausse, le suivi ne vaut plus rien ;
- **pas encore parfait** : mise en page, statistiques avancées, chat — cela se corrige après.

## 13. Hors périmètre — V1

> 1. Que ne construisez-vous délibérément pas encore, même si c'est connexe ?
> 2. Que répondriez-vous à quelqu'un qui demande « pourquoi ça ne fait pas X » pour chaque élément exclu ?
> 3. Y a-t-il ici quelque chose qu'un lecteur novice supposerait probablement inclus ?

**Décidé (2026-11-05)** : le téléchargement du document final n'est **plus** hors périmètre (voir §6). Le Won't Have retenu est celui des consignes du professeur : paiement en ligne intégré · signature électronique des documents officiels · intégration avec des systèmes externes (Campus France…) · IA de prédiction des délais · automatisation complète de la génération de documents.

| Exclu | Pourquoi |
|---|---|
| Paiement en ligne | Les documents demandés ne sont pas payants dans ce processus ; le paiement relève du module M4 (FDS Pay) |
| Signature électronique des documents officiels | Le document officiel reste l'original signé et cacheté par la Faculté |
| Intégration avec des systèmes externes (Campus France, universités partenaires…) | Elle dépend de partenaires hors de notre contrôle ; l'étudiant transmet lui-même son document |
| IA de prédiction des délais | Le délai cible par type de document (§6) suffit, et il n'y a pas de données pour prédire |
| Génération automatique des documents | Le document est produit par le service, hors de l'application ; l'agent le dépose seulement |

**Ce qu'un lecteur supposerait inclus, et qui ne l'est pas :**
- **une application mobile** — FDS Admin est une application web, utilisable depuis le navigateur d'un téléphone ;
- **les notifications par SMS** — seul l'e-mail est prévu ;
- **un écran de création des comptes du personnel** — ces comptes sont créés par l'administrateur du système (§9) ;
- **d'autres facultés** — seule la Faculté des Sciences est concernée.

## 14. Documents liés

> 1. De quels autres documents un nouveau lecteur a-t-il besoin, et dans quel ordre ?
> 2. Existe-t-il une carte canonique unique de tous les documents du projet, ou cette liste risque-t-elle de devenir une seconde copie qui dérive ?

**Ordre de lecture** : ce PRD → `NFR.md` → `SOLUTION_DESIGN.md` → `PLAN.md` → `GLOSSARY.md`.

**Source** : le cahier des charges du Projet 1, dans `exploration/cahier-des-charges-projet1/` — matière première, jamais citée comme décision.

**Carte canonique de tous les documents** : `AGENTS.md` — cette liste-ci ne la recopie pas.

---

*PRD.md — FDS_ADMIN-UEH — V1.*
