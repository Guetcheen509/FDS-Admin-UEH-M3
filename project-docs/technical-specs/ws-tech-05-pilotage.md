---
created: 2026-11-07T00:20:00Z
updated: 2026-11-07T01:30:38Z
---

# WS-05 — Pilotage : spécification technique

**Ce que couvre ce document.** Comment WS-05 est construit au 2026-11-07 (epic-004). Le comportement est dans `functional-specs/ws-func-05-pilotage.md`.

## 1. Types de documents — US-016

| Couche | Fichiers | Rôle |
|---|---|---|
| DAL | `dal_document_types.py` | `DocumentTypeRepository` : `list_all`, `get`, `label_taken` (sans casse, `func.lower`), `add`, `update` (modification partielle, `DocumentTypeChanges`) |
| BLL | `bll_document_types.py` | Responsable seulement (403) ; `clean_label`, `check_delay` (bornes dans `ent_reference.py`) ; 409 doublon ; 404 `DocumentTypeMissingError` |
| API | `api/v1/document_types.py` | `GET`/`POST /admin/document-types`, `PATCH /admin/document-types/{id}` |

La table `document_types` existait depuis la migration `0001` (colonne `active` comprise) : aucune migration. La lecture des types actifs au formulaire reste `RequestRepository.list_active_document_types`. `tests/conftest.py` remet les trois types de la migration après chaque test.

## 2. Filtres — US-018

`bll/bll_search.py` : `build_filters(repo, type, texte, du, au)` valide (422) et produit `RequestFilters` (texte replié par `fold` : minuscules, sans accents ; bornes en `datetime` d'Haïti, fin exclusive au lendemain minuit) ; `apply` filtre **en Python** les demandes lues par `list_views(statut)`. `GET /requests?status=&type=&q=&from=&to=`. Frontend : `SearchBar` dans `pages/agent-queue`, `getRequests(filters)` / `filtersToQuery`.

## 3. Tableau de bord — US-020

`bll/bll_dashboard.py` : `build_dashboard(repo, actor, now)` → `Dashboard` (total, `by_status`, 7 et 30 jours, `average_days_to_ready`, `blocked`, `to_take`), à partir de `list_views()` et de `RequestRepository.first_entered(PRETE)` (minimum de `changed_at` par demande dans `status_history`). `GET /api/v1/dashboard` (`api/v1/dashboard.py`) contrôle le rôle, expire les demandes en retard (`expire_and_notify`), puis recalcule si besoin. Frontend : `pages/dashboard`, `shared/api/dashboard.ts` ; menu dans `shared/config/navigation.ts` ; `homePathForRole('responsable')` = `/tableau-de-bord`.

## 4. Statistiques — US-025

`bll/bll_statistics.py` : `require_access` (responsable), `build_statistics(repo, ratings, actor, filters, now)` → `Statistics` (réutilise `bll_search.apply`, `bll_dashboard.average_days` et `IN_PROGRESS`, `first_entered(PRETE)`, `RatingRepository.all`, `bll_ratings.is_satisfied`) ; `to_csv` (BOM UTF-8, `;`, virgule décimale, dates d'Haïti). `api/v1/statistics.py` : `GET /statistics` et `GET /statistics.csv` (`Content-Disposition: attachment`, `no-store`). Frontend : `pages/statistics`, `shared/api/statistics.ts` (`getStatisticsReport` → `Blob`).

## 5. Tests

`test_document_types.py`, `test_search.py`, `test_dashboard.py`, `test_statistics.py` ; frontend `document-types.test.tsx`, `dashboard.test.tsx`, recherche dans `lifecycle.test.tsx`.
