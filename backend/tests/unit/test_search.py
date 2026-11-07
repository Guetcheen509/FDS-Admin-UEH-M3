from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_lifecycle, bll_requests, bll_search
from app.core.exceptions import DateRangeError, DocumentTypeNotFoundError, ForbiddenError, InvalidDateFilterError
from app.dal.dal_requests import RequestRepository
from app.main import app
from tests.conftest import auth_headers, card_upload

client = TestClient(app)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


@pytest.fixture
def requests(repo, student, other_student):
    """Trois demandes : deux du premier étudiant (relevé le 3, attestation le 5), une de l'autre (le 5)."""
    def submit(who, type_id, year, day):
        # 15 h UTC = 10 h ou 11 h à Port-au-Prince : même jour en Haïti.
        now = datetime(2026, 11, day, 15, 0, tzinfo=UTC)
        return bll_requests.submit_request(repo, who, type_id, year, now=now, card=card_upload())
    return [
        submit(student, 1, "MPC-II", 3),
        submit(student, 2, None, 5),
        submit(other_student, 2, None, 5),
    ]


def ids(repo, agent, **criteria):
    filters = bll_search.build_filters(repo, **criteria)
    return sorted(v.request.id for v in bll_lifecycle.list_requests(repo, agent, None, filters))


def test_by_type(repo, agent, requests):
    assert ids(repo, agent, document_type_id=2) == sorted([requests[1].id, requests[2].id])


def test_by_ticket_part_and_name_without_case_or_accents(repo, agent, requests, other_student):
    assert ids(repo, agent, text=requests[0].ticket[-12:].lower()) == [requests[0].id]
    # Les comptes de test s'appellent tous « … Test » : on cherche par le prénom, sans accent.
    assert ids(repo, agent, text=other_student.first_name.upper()) == [requests[2].id]
    assert ids(repo, agent, text="etudiant") == sorted([requests[0].id, requests[1].id])
    assert bll_search.fold("Élodie Pétion") == "elodie petion"


def test_by_dates_bounds_included(repo, agent, requests):
    assert ids(repo, agent, start_day="2026-11-05") == sorted([requests[1].id, requests[2].id])
    assert ids(repo, agent, end_day="2026-11-03") == [requests[0].id]
    assert ids(repo, agent, start_day="2026-11-03", end_day="2026-11-03") == [requests[0].id]
    assert ids(repo, agent, start_day="2026-11-06") == []


def test_criteria_combine(repo, agent, requests, student):
    assert ids(repo, agent, document_type_id=2, text="ÉTUDIANT", start_day="2026-11-04") == [requests[1].id]


def test_late_evening_in_haiti_counts_for_that_day(repo, agent, student):
    # 2026-11-06 02:00 UTC = 2026-11-05 21:00 à Port-au-Prince.
    late = bll_requests.submit_request(repo, student, 2, None, now=datetime(2026, 11, 6, 2, 0, tzinfo=UTC), card=card_upload())
    assert ids(repo, agent, start_day="2026-11-05", end_day="2026-11-05") == [late.id]


@pytest.mark.parametrize("bad", ["05/11/2026", "2026-13-01", "demain"])
def test_invalid_date_is_refused(repo, bad):
    with pytest.raises(InvalidDateFilterError):
        bll_search.build_filters(repo, start_day=bad)


def test_reversed_range_and_unknown_type_are_refused(repo):
    with pytest.raises(DateRangeError):
        bll_search.build_filters(repo, start_day="2026-11-06", end_day="2026-11-05")
    with pytest.raises(DocumentTypeNotFoundError):
        bll_search.build_filters(repo, document_type_id=999)


def test_students_never_search_the_queue(repo, student):
    with pytest.raises(ForbiddenError):
        bll_lifecycle.list_requests(repo, student, None, bll_search.build_filters(repo, text="x"))


def test_api_filters(agent, student, requests):
    h = auth_headers(agent)
    found = client.get("/api/v1/requests", params={"type": 2, "from": "2026-11-05", "to": "2026-11-05"}, headers=h)
    assert found.status_code == 200 and len(found.json()) == 2
    assert len(client.get("/api/v1/requests", headers=h).json()) == 3
    assert client.get("/api/v1/requests", params={"from": "hier"}, headers=h).status_code == 422
    assert client.get("/api/v1/requests", params={"type": 999}, headers=h).status_code == 422
    assert client.get("/api/v1/requests", params={"from": "2026-11-06", "to": "2026-11-01"}, headers=h).status_code == 422
    assert client.get("/api/v1/requests", params={"q": "x"}, headers=auth_headers(student)).status_code == 403
