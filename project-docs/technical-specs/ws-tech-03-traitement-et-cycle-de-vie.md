---
created: 2026-11-06T22:58:00Z
updated: 2026-11-07T01:30:38Z
---

# WS-03 — Traitement et cycle de vie : spécification technique

**Ce que couvre ce document.** Comment WS-03 est construit au 2026-11-07 (epics 001 à 004). Le comportement est dans `functional-specs/ws-func-03-traitement-et-cycle-de-vie.md`.

## 1. La machine à états — `bll/bll_lifecycle.py`

- `NEXT_STATUS` : la chaîne en avant ; `next_status_for(actor, statut)` ne renvoie un statut qu'à l'agent.
- `REJECTABLE = {recue, en_traitement}`, `can_reject(actor, statut)`, `clean_reason` (obligatoire, 500 caractères), `reject_request`.
- `erase_on_entering(statut)` : `PERSONAL_ATTACHMENT_KINDS` (carte, justificatif) si le statut est dans `FINAL_STATUSES`, sinon rien. **Tout chemin vers un statut final doit le passer** : aujourd'hui `advance_request` (Remise), `reject_request` (Rejetée), `bll_requests.cancel_request` (Annulée) ; demain l'expiration.
- `get_request_detail` : 404 si la demande n'existe pas ou n'appartient pas à l'étudiant connecté.

## 2. Écriture conditionnelle — `RequestRepository.change_status`

`change_status(request_id, expected, new, author_id, at, erase_kinds=..., rejection_reason=None)` fait, **dans une seule transaction** : `UPDATE requests SET status = new WHERE id = ... AND status = expected` ; si aucune ligne n'a changé, `rollback` et `False` (la BLL lève 409) ; sinon une ligne `status_history`, l'effacement des pièces des natures demandées (`content = NULL`, `deleted_at = at`), puis `commit`.

## 3. API — `api/v1/requests.py`

| Route | Rôle |
|---|---|
| `GET /requests?status=` | file (personnel) ; statut inconnu → 422 |
| `GET /requests/{id}` | détail : historique, pièces, `next_status`, `can_reject`, `can_edit`, `rejection_reason` |
| `PATCH /requests/{id}/status` | avancer (`{"status": ...}`) |
| `POST /requests/{id}/reject` | rejeter (`{"reason": ...}`) |

Chaque route qui change un statut appelle ensuite `_notify` (WS-04).

## 4. Données

`status_history` (`old_status`, `new_status`, `changed_at`, `author_id`) ; `requests.rejection_reason` (migration `0006`). Horodatages en UTC.

## 5. Frontend

`pages/agent-queue` : filtres par statut avec compteurs, panneau de détail, bouton du prochain statut, formulaire de rejet (si `canReject`) ; rafraîchi toutes les `REFRESH_INTERVAL_MS`. `entities/request` : `StatusBadge`, `StatusTimeline`, `StatusHistory`.

## 6. Tests

`test_bll_lifecycle.py`, `test_api_lifecycle.py` (matrice des droits), `test_reject.py`, `test_erase_on_final.py`, `test_epic003_integration.py` (rejet et annulation : effacement et e-mail ; rien sur un refus).

## 7. Expiration — US-017 (ADR-007)

- `bll_lifecycle.expire_overdue(repo, now)` : parcourt `list_views(SOUMISE)`, et pour chaque échéance atteinte (`expected_expiry_at <= now`, comparée en Python) appelle `change_status(SOUMISE → EXPIREE, author_id=None, erase_kinds=erase_on_entering(EXPIREE))`, conditionnel. Renvoie les demandes expirées.
- `api/v1/requests.expire_and_notify(background, sender, repo)` : expire puis met l'e-mail en arrière-plan ; appelée par `GET /requests`, `GET /my-requests`, `GET /requests/{id}`, `GET /dashboard` et la route interne.
- `POST /api/v1/internal/expire` (`api/v1/internal.py`, hors schéma OpenAPI) : en-tête `X-Cron-Token` comparé en temps constant à `settings.cron_token` (`bll_cron.check_cron_token`) ; absent ou faux → 401 ; sans `CRON_TOKEN` sur le serveur → 503.
- `.github/workflows/expire.yml` : `cron: "0 11 * * *"` (7 h à Port-au-Prince en été) et `workflow_dispatch` ; `curl` avec reprises (l'API gratuite se réveille) et `--fail-with-body`. Secret GitHub `CRON_TOKEN` = variable Render `CRON_TOKEN` (`render.yaml`, `sync: false`).

## 8. Document final — US-019

`bll_attachments.upload_final_document` (agent, demande Prête, PDF reconnu au contenu, `FinalDocumentNotPdfError`) et `can_upload_final` ; `RequestRepository.replace_final_document` (supprime l'ancien, ajoute le nouveau, une transaction). `POST /api/v1/requests/{id}/final-document` (multipart `file`) → 201 ; `can_upload_final` dans les réponses. Téléchargement : `GET /requests/{id}/attachments/{aid}`. Frontend : `FinalDocumentUpload` dans `pages/agent-queue`, `uploadFinalDocument` ; `AttachmentList` affiche « Télécharger le document ».

Tests : `test_expiration.py`, `test_final_document.py`.

## 9. Archivage — US-022

`bll_lifecycle.is_archived(statut, dernière date, maintenant)` (`ARCHIVE_AFTER` = 183 jours, statuts de `FINAL_STATUSES`) et `split_archived` ; dernière date par demande : `RequestRepository.last_changes()` (maximum de `status_history.changed_at`). `list_requests(..., archived)`, `list_my_requests(..., archived)`, `RequestDetail.archived` ; `GET /requests?archived=true`, `GET /my-requests?archived=true`, champ `archived`. Aucune migration. Frontend : `shared/ui/ArchiveTabs`. Tests : `test_archive.py`.
