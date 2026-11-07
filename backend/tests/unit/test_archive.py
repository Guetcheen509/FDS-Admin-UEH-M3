from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_dashboard, bll_lifecycle, bll_requests
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus
from app.main import app
from tests.conftest import auth_headers, card_upload

client = TestClient(app)
S = RequestStatus
NOW = datetime.now(UTC)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _closed(repo, student, agent, days_ago: int) -> int:
    """Une demande menée jusqu'à la Remise il y a `days_ago` jours."""
    at = NOW - timedelta(days=days_ago)
    request_id = bll_requests.submit_request(repo, student, 2, None, now=at - timedelta(days=2), card=card_upload()).id
    for step in ("recue", "en_traitement", "prete", "remise"):
        bll_lifecycle.advance_request(repo, agent, request_id, step, now=at)
    return request_id


def test_threshold_is_183_days():
    last = datetime(2026, 1, 1, tzinfo=UTC)
    assert not bll_lifecycle.is_archived(S.REMISE, last, last + timedelta(days=183))
    assert bll_lifecycle.is_archived(S.REMISE, last, last + timedelta(days=183, seconds=1))
    assert not bll_lifecycle.is_archived(S.RECUE, last, last + timedelta(days=400))
    assert not bll_lifecycle.is_archived(S.REMISE, None, last)


@pytest.mark.parametrize("status", [S.REMISE, S.REJETEE, S.ANNULEE, S.EXPIREE])
def test_every_final_status_can_be_archived(status):
    last = datetime(2026, 1, 1, tzinfo=UTC)
    assert bll_lifecycle.is_archived(status, last, last + timedelta(days=200))


def test_lists_split_current_and_archived(repo, student, agent):
    old = _closed(repo, student, agent, 200)
    recent = _closed(repo, student, agent, 10)
    waiting = bll_requests.submit_request(repo, student, 1, "MPC-II", card=card_upload()).id
    current = {v.request.id for v in bll_lifecycle.list_requests(repo, agent)}
    archives = {v.request.id for v in bll_lifecycle.list_requests(repo, agent, archived=True)}
    assert current == {recent, waiting} and archives == {old}
    assert {v.request.id for v in bll_lifecycle.list_my_requests(repo, student)} == {recent, waiting}
    assert {v.request.id for v in bll_lifecycle.list_my_requests(repo, student, archived=True)} == {old}


def test_old_but_unfinished_request_is_never_archived(repo, student, agent):
    request_id = bll_requests.submit_request(repo, student, 2, None, now=NOW - timedelta(days=300), card=card_upload()).id
    bll_lifecycle.advance_request(repo, agent, request_id, "recue", now=NOW - timedelta(days=299))
    assert [v.request.id for v in bll_lifecycle.list_requests(repo, agent)] == [request_id]


def test_detail_and_dashboard(repo, student, agent):
    old = _closed(repo, student, agent, 200)
    detail = bll_lifecycle.get_request_detail(repo, student, old)
    assert detail.archived and detail.next_status is None
    assert bll_dashboard.build_dashboard(repo, agent).total == 1


def test_api(repo, student, other_student, agent):
    old = _closed(repo, student, agent, 200)
    _closed(repo, other_student, agent, 200)
    h = auth_headers(student)
    assert client.get("/api/v1/my-requests", headers=h).json() == []
    mine = client.get("/api/v1/my-requests", params={"archived": "true"}, headers=h).json()
    assert [(r["id"], r["archived"]) for r in mine] == [(old, True)]
    assert len(client.get("/api/v1/requests", params={"archived": "true"}, headers=auth_headers(agent)).json()) == 2
    assert client.get(f"/api/v1/requests/{old}", headers=h).json()["archived"] is True
