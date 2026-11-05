---
created: 2026-09-08T17:38:40Z
updated: 2026-11-05T18:07:17Z
---

@AGENTS.md

## Claude Code

*(Instructions propres à Claude Code uniquement — sinon ce fichier reste l'import ci-dessus et la section ci-dessous. Ne dupliquez pas le contenu d'`AGENTS.md` ici.)*

### À décider avant d'utiliser la compétence `epic` ou `user-story`

**Ces deux compétences sont écrites GitHub d'abord.** Leurs procédures de création, de mise à jour, de clôture et de suppression appellent `gh` pour créer une issue, l'ajouter à un tableau Projects, et ouvrir puis fermer des Milestones. C'est une façon légitime de suivre le travail, et ce n'est pas la seule : **c'est donc un choix que vous faites une fois et que vous consignez ici**, et non quelque chose à redécouvrir chaque fois qu'une compétence vous dit de lancer une commande qui échoue.

**Décidé (2026-11-05) : le travail est suivi sur GitHub** — voir `project-docs/PROJECT_WORKFLOW.md` § Suivi du travail.

> Dépôt : `Guetcheen509/FDS-Admin-UEH-M3`. Tableau Projects : « FDS_ADMIN-UEH ». Un Milestone par Epic, portant exactement le nom du dossier de l'Epic. Les compétences `epic` et `user-story` doivent avoir `[OWNER]/[REPO]` et `[TRACKER_PROJECT_NUMBER]` / `[Tracker Project Name]` renseignés **avant la première user story** — la création d'une story apparie un Milestone sur son titre exact, donc un titre erroné échoue à mi-parcours, après que le fichier de spécification a déjà été écrit.

**Pourquoi cela appartient ici et non aux compétences.** Une compétence est une procédure ; l'outil de suivi que vous employez est une propriété de votre projet. Mettre la réponse dans le seul fichier que chaque session charge signifie que les compétences restent identiques pour tout le monde et que la décision est énoncée une seule fois, là où elle est lue.

### Une note sur la langue

Ce kit est la version française. **Sa prose est en français ; ses chemins, ses noms de fichiers et tous ses identifiants de code sont en anglais** — et ce n'est pas un oubli. Les noms de couches Feature-Sliced Design sont fixés par la méthode et le linter Steiger les reconnaît littéralement ; les préfixes du backend (`ent_`, `dal_`, `bll_`) sont vérifiés par un test ; et c'est le vocabulaire de la documentation technique que vous lirez pour le reste de votre carrière.

**Si vous écrivez en français dans ce projet, gardez cette séparation.** Un dossier `revues/` à côté d'un `reviews/` cité par cinq documents coûte plus cher que la traduction ne rapporte.
