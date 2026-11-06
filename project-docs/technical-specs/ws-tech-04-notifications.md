---
created: 2026-11-06T23:10:00Z
updated: 2026-11-06T23:07:10Z
---

# WS-04 — Notifications : spécification technique

**Ce que couvre ce document.** Comment les e-mails sont construits au 2026-11-06 (US-010, US-015). Le comportement est dans `functional-specs/ws-func-04-notifications.md`.

## 1. Composer — `bll/bll_notifications.py`

`status_email(view, statut, motif=None) -> OutgoingEmail | None` : `STATUS_TEXT` et `STATUS_LABEL` pour chaque statut, `_details` (ticket à conserver, pièces à apporter, motif) ; `None` si l'étudiant n'a pas d'adresse. Lien construit depuis `FRONTEND_URL`. Fonction pure, testée sans réseau.

## 2. Envoyer — `dal/dal_email.py` (seul fichier qui parle au réseau)

`get_email_sender()` choisit `BrevoEmailSender` (API HTTPS de Brevo, ADR-013) si `BREVO_API_KEY` est posée ; sinon `SmtpEmailSender` si `SMTP_PASSWORD` l'est ; sinon `NullEmailSender`. Un échec est journalisé (`email_failed`, sans le contenu) et n'est jamais remonté.

## 3. Brancher — `api/v1/requests.py`

`_notify(background, sender, view, statut, motif=None)` met l'envoi dans `BackgroundTasks`. Il est appelé par `POST /requests` (Soumise), `PATCH /requests/{id}/status`, `POST /requests/{id}/reject` (avec `rejection_reason`) et `POST /requests/{id}/cancel`, **après** l'appel à la BLL : une exception de la BLL (409, 403…) empêche donc l'envoi. L'expéditeur est une dépendance (`Depends(get_email_sender)`), remplacée dans les tests.

## 4. Configuration (Render)

| Variable | État au 2026-11-06 |
|---|---|
| `BREVO_API_KEY` | **à poser** par le capitaine |
| `EMAIL_FROM` | adresse du capitaine, à vérifier dans Brevo |
| `FRONTEND_URL` | `render.yaml` |

## 5. Tests

`tests/unit/test_notifications.py` (gabarits de chaque statut, un e-mail par étape, rien sur un refus, aucun contenu de fichier) et `test_epic003_integration.py` (rejet avec motif, annulation), avec une fixture `capture` qui remplace l'expéditeur.
