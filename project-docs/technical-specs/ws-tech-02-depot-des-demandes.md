---
created: 2026-11-06T22:58:00Z
updated: 2026-11-07T00:03:22Z
---

# WS-02 — Dépôt des demandes : spécification technique

**Ce que couvre ce document.** Comment WS-02 est construit au 2026-11-06 (US-004, US-011, US-013). Le comportement est dans `functional-specs/ws-func-02-depot-des-demandes.md`.

## 1. Données

- `requests` (migration `0001`) : `ticket` (unique), `student_id`, `document_type_id`, `study_year`, `status` (CHECK sur les huit statuts), `submitted_at`, `expected_expiry_at` ; `rejection_reason` depuis `0006` (WS-03).
- `attachments` (migration `0005`, ADR-014 : fichiers dans PostgreSQL) : `request_id`, `kind` (CHECK `carte` / `justificatif` / `document_final`), `filename`, `content_type`, `size`, `content` (`LargeBinary`, **NULL une fois effacé**), `uploaded_at`, `deleted_at`.
- Constantes dans `entities/ent_reference.py` : `STUDY_YEARS`, `AttachmentKind`, `MAX_ATTACHMENT_BYTES` (4 Mo), `MAX_ATTACHMENTS_PER_REQUEST` (5).

## 2. Couches

| Couche | Fichiers | Rôle |
|---|---|---|
| BLL | `bll_requests.py` | `submit_request` (ticket à la date d'Haïti, carte obligatoire), `modify_request`, `cancel_request`, `can_edit` ; `_own_submitted` vérifie la propriété (404) et le statut Soumise (`RequestLockedError`, 409) |
| BLL | `bll_attachments.py` | `detect_content_type` (signatures `%PDF-`, PNG, JPEG), `clean_filename`, `check_upload` / `check_uploads`, `read_attachment` (droits de la demande ; 404, 410) |
| DAL | `dal_requests.py` | `add(new, author_id, attachments)` — demande, historique et fichiers **en une transaction** ; `update_submitted(...)` — **conditionnelle** sur `status = 'soumise'`, remplace les natures données et ajoute une ligne d'historique Soumise → Soumise (affichée « (modifiée) ») ; `list_attachments`, `get_attachment` |
| API | `api/v1/requests.py` | `POST /requests` et `PATCH /requests/{id}` en **multipart** (`document_type_id`, `study_year`, `card`, `attachments`) ; `_upload` lit au plus 4 Mo + 1 octet ; `POST /requests/{id}/cancel` ; `GET /requests/{id}/attachments/{aid}` (`Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, nom de fichier assaini) |

La route n'importe jamais `entities` (contrôle `test_architecture.py`) : elle passe par `bll_attachments.upload(...)`.

## 3. Frontend

- `shared/api/http.ts` : `apiPostForm`, `apiPatchForm`, `apiGetBlob` ; `shared/api/requests.ts` : `submitRequest`, `modifyRequest`, `cancelRequest`, `getAttachmentFile` (FormData, jeton de la session).
- `pages/new-request` : formulaire et `FilePicker` (refus local) ; `pages/my-requests` : liste, détail, `EditActions` si `canEdit` (décidé par la BLL, jamais par le frontend).
- `entities/request/AttachmentList` : « Ouvrir » lit le fichier avec le jeton et l'ouvre dans un onglet.

## 4. Tests

`tests/unit/test_bll_requests.py`, `test_api_requests.py`, `test_attachments.py`, `test_modify_cancel.py` ; `tests/conftest.py` (`PDF`, `PNG`, `JPG`, `card_upload`, `card_files`). Frontend : `tests/rendered/` (soumission, modifier et annuler).
