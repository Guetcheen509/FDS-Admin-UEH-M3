---
created: 2026-11-06T02:00:00Z
updated: 2026-11-06T01:59:32Z
---

# WS-00 — Socle technique : spécification fonctionnelle

**Ce que couvre ce document.** Le comportement observable du socle livré par l'epic-001 (US-001 à US-003) : ce que voit un visiteur du site, et ce que vit un membre de l'équipe qui livre du code. L'implémentation est dans `technical-specs/ws-tech-00-socle-technique.md`. **Point de départ** : WS-00 n'existait pas avant l'epic-001 ; ce document couvre donc tout le Workstream tel qu'il est au 2026-11-06. La tâche quotidienne (expiration, archivage), qui appartient aussi à WS-00, n'est pas encore construite (epic-004).

## 1. Ce que voit un visiteur

- **Une adresse unique** : https://fds-admin-ueh-m3.vercel.app. Les pages se rechargent et se partagent par leur adresse (`/nouvelle-demande`, `/mes-demandes`, `/agent`) sans tomber sur une erreur.
- **Une même coque sur toutes les pages**, d'après les maquettes du cahier des charges (`SOLUTION_DESIGN.md` ADR-011) : la photo du campus en fond sous un voile bleu nuit, un panneau latéral avec le logo « FA » et le menu, un en-tête avec le titre de la page et l'utilisateur, le contenu sur des cartes blanches. Sur téléphone, le panneau passe au-dessus du contenu.
- **L'état du service** sur la page d'accueil :
  - « ✓ API disponible » quand l'API répond ;
  - « Connexion à l'API en cours… (jusqu'à une minute au réveil) » pendant le chargement ;
  - « L'API ne répond pas pour le moment. Réessayez dans un instant. » et un bouton **Réessayer** en cas d'échec.
- **Le réveil de l'API** : après 15 minutes sans visite, l'API dort ; la première requête suivante peut prendre jusqu'à une minute (accepté, `NFR.md` § Fiabilité). Avant une démonstration, ouvrir `https://fds-admin-api.onrender.com/api/v1/health` pour la réveiller.
- **Les messages** sont en français et vouvoient ; un refus de l'API s'affiche avec son message, jamais avec un code technique.

## 2. Ce que vit l'équipe qui livre

1. Une branche par story (`us-NNN-<slug>`), puis une Pull Request vers `main`.
2. Sur la PR, **deux contrôles obligatoires** — `backend` et `frontend` — et un **aperçu Vercel** dont l'adresse est commentée sur la PR par Vercel. L'aperçu appelle l'API de production.
3. **`main` refuse** : un push direct, un push forcé, une suppression, et la fusion d'une PR dont un contrôle est rouge ou qui n'est pas à jour avec `main` — administrateurs compris.
4. À la fusion : Vercel met le frontend en production ; Render reconstruit l'API **une fois la CI de `main` passée**, applique les migrations de base au démarrage, puis bascule. Compter environ deux minutes.
5. Le contrôle de santé de Render interroge `/api/v1/health` en continu : une version qui ne démarre pas n'est pas mise en service.

## 3. Refus et cas limites

| Situation | Ce qui se passe |
|---|---|
| Un contrôle d'architecture échoue (import interdit, préfixe manquant, slice FSD fautive) | Le job de CI est rouge ; la PR ne peut pas être fusionnée |
| Une fonction atteint un score CRAP de 30 | Le job `backend` est rouge |
| La racine de l'API (`/`) est ouverte | `{"detail":"Not Found"}` : l'API ne sert que `/api/v1/…` ; ce n'est pas une panne |
| `/docs` en production | 404 : la documentation de l'API n'est publiée qu'en développement |
| Le site appelle l'API depuis une origine non autorisée | Le navigateur bloque l'appel (CORS) ; seule l'adresse Vercel de production est autorisée |
