---
created: 2026-11-06T15:25:00Z
updated: 2026-11-06T17:47:43Z
---

# WS-01 — Comptes et accès : spécification technique

**Ce que couvre ce document.** Comment WS-01 est construit au 2026-11-06 (epic-002). Le comportement est dans `functional-specs/ws-func-01-comptes-et-acces.md`. **Point de départ** : tout WS-01 a été construit par l'epic-002.

## 1. Données — table `users`

`id`, `first_name`, `last_name`, `email` (unique), `student_number` (unique, étudiants seulement), `password_hash`, `role` (CHECK `etudiant` / `agent` / `responsable`), `created_at`, et depuis la migration `0003` : `failed_login_count` (0), `locked_until`, `reset_token_hash`, `reset_token_expires_at`. Les e-mails sont stockés en minuscules ; l'unicité est aussi vérifiée sans casse (`func.lower`). La migration `0004` a supprimé les deux utilisateurs émulés du squelette et leurs données.

## 2. Mots de passe et jetons — `app/core/security.py`

- **Hachage** : `bcrypt(base64(sha256(mot de passe)))`. bcrypt ne lit que 72 octets et sa version 5 refuse au-delà : le condensé préalable évite de tronquer ou de refuser un long mot de passe. `verify_password` renvoie `False` pour un hachage absent ou illisible (comptes sans mot de passe).
- **JWT** : PyJWT, HS256, charge utile `sub` (identifiant), `role`, `iat`, `exp` ; `sub`, `iat`, `exp` exigés à la lecture. Signé avec `JWT_SECRET` — **sans valeur par défaut** (l'API refuse de démarrer sans elle), générée par Render (`generateValue`), posée dans `tests/conftest.py` pour les tests. Durée : `JWT_LIFETIME_HOURS` = 8.
- **Lien de réinitialisation** : `secrets.token_urlsafe(32)` ; seul `sha256(jeton)` (64 caractères hexadécimaux) est stocké, avec l'expiration à +1 h.

## 3. Couches

| Couche | Fichiers | Rôle |
|---|---|---|
| BLL | `bll_accounts.py` | Inscription, comptes du personnel (`create_staff`, `set_staff_password`), règles de saisie |
| BLL | `bll_auth.py` | `authenticate` (compteur d'échecs, blocage 5 / 15 min), `current_user` (401) |
| BLL | `bll_password_reset.py` | Demande et usage du lien ; e-mail préparé comme `OutgoingEmail` |
| BLL | `bll_access.py` | `require_role` (403) ; utilisé par `bll_requests` et `bll_lifecycle`, qui reçoivent l'utilisateur connecté (`actor`) et vérifient la propriété (404) |
| DAL | `dal_users.py` | `UserRepository` : création, recherche par e-mail ou jeton, échecs, mot de passe, jeton |
| DAL | `dal_email.py` | **Seul fichier qui parle au serveur SMTP** : `SmtpEmailSender` (STARTTLS, 20 s, échec journalisé sans faire échouer la requête), `NullEmailSender` sans `SMTP_PASSWORD` ; jamais le contenu d'un e-mail dans les journaux |
| API | `api/v1/auth.py`, `deps.py` | `/auth/register`, `/auth/login`, `/auth/me`, `/auth/forgot-password` (202, envoi en `BackgroundTasks`), `/auth/reset-password` ; `get_current_user` (`HTTPBearer`) sur toute route privée |
| Outil | `backend/tools/manage_staff.py` | Script de l'administrateur du système (`getpass`, aucune option de mot de passe) |

**Exceptions → HTTP** (`core/exception_handlers.py`) : `InvalidAccountError` 422, `ConflictError` 409, `AuthenticationError` 401 (+ `WWW-Authenticate: Bearer`), `ForbiddenError` 403, `RequestNotFoundError` 404, `AccountLockedError` 423, `InvalidResetTokenError` 400.

## 4. Frontend

- `shared/api/token.ts` : **seul lecteur** du `localStorage` (clé `fds-admin.token`, ADR-012). `shared/api/http.ts` ajoute `Authorization: Bearer` à chaque requête et **efface le jeton sur toute réponse 401**.
- `entities/session` : `useSession` (requête `/auth/me` si un jeton existe), `useShellSession(actif)` (utilisateur, menu du rôle, déconnexion), `homePathForRole`, libellés des rôles.
- `app/RequireRole.tsx` : garde des routes privées (sans session → `/connexion`, mauvais rôle → son espace). **Ce n'est pas un contrôle de sécurité** : l'API refuse de toute façon.
- Pages : `login`, `register`, `forgot-password`, `reset-password` (gabarit `shared/ui/AuthLayout`, maquette A.1).

## 5. Configuration de production (Render)

| Variable | Origine |
|---|---|
| `JWT_SECRET` | générée par Render |
| `FRONTEND_URL` | `render.yaml` (`https://fds-admin-ueh-m3.vercel.app`) |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | posées à la main par le capitaine (mot de passe **d'application** Gmail) |

## 6. Tests

`tests/conftest.py` fournit de vrais comptes (`student`, `other_student`, `agent`, `responsable`) et `auth_headers(user)`. `test_api_lifecycle.py` porte la **matrice des droits** (401 sur chaque route privée ; 15 cas rôle × route). L'envoi SMTP est testé avec un faux serveur ; la migration `0004` sur une base où un vrai compte côtoie les émulés.
