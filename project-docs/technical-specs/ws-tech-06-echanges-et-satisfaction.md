---
created: 2026-11-07T01:30:00Z
updated: 2026-11-07T01:30:38Z
---

# WS-06 — Échanges et satisfaction : spécification technique

**Ce que couvre ce document.** Comment WS-06 est construit au 2026-11-07 (epic-005). Le comportement est dans `functional-specs/ws-func-06-echanges-et-satisfaction.md`.

## 1. Messages — US-023

| Couche | Fichiers | Rôle |
|---|---|---|
| Données | migration `0007`, `MessageRow` | Table `messages` (`request_id`, `author_id`, `body`, `created_at`) |
| DAL | `dal_messages.py` | `MessageRepository.list_for_request` (avec le rôle de l'auteur), `add` |
| BLL | `bll_messages.py` | Droits par `bll_lifecycle.get_request_detail` (404) ; écrivains `WRITERS` = étudiant, agent (403 sinon) ; `clean_body` (422) ; `ArchivedRequestError` (409) ; `can_write` ; renvoie la demande à notifier quand l'agent écrit |
| Notifications | `bll_notifications.new_message_email` | Lien, jamais le texte |
| API | `api/v1/messages.py` | `GET`/`POST /requests/{id}/messages` → `{messages: [{author_role, mine, body, created_at}], can_write}` |
| Frontend | `entities/request/ui/MessageThread.tsx`, `shared/api/messages.ts` | Fil, compteur, envoi ; `refetchInterval` = 30 s |

## 2. Évaluation — US-024

| Couche | Fichiers | Rôle |
|---|---|---|
| Données | migration `0008`, `RatingRow` | Table `ratings`, `request_id` **unique**, `score` CHECK 1–5, `comment` |
| DAL | `dal_ratings.py` | `RatingRepository.get`, `all`, `add` (la contrainte UNIQUE tranche deux envois simultanés → `DuplicateKeyError`) |
| BLL | `bll_ratings.py` | `rate_request` (étudiant, Remise, non archivée, une fois → 409), `check_score`, `clean_comment` (422), `can_rate`, `get_rating`, `is_satisfied` (`SATISFIED_FROM` = 4) |
| API | `api/v1/ratings.py` | `GET`/`POST /requests/{id}/rating` → `{rating, can_rate}` |
| Frontend | `entities/request/ui/RatingPanel.tsx`, `shared/api/ratings.ts` | Étoiles en `radiogroup`, commentaire, envoi ; rien d'affiché sans objet |

## 3. Tests

`tests/unit/test_messages.py`, `tests/unit/test_ratings.py` ; `frontend/tests/rendered/messages.test.tsx`, `rating.test.tsx`. `tests/conftest.py` vide `ratings` et `messages` entre les tests.
