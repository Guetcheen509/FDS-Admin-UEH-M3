from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_dashboard, bll_lifecycle, bll_requests
from app.core.exceptions import ForbiddenError
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus
from app.main import app
from tests.conftest import auth_headers, card_upload

client = TestClient(app)
S = RequestStatus
NOW = datetime(2026, 11, 20, 15, 0, tzinfo=UTC)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _submit(repo, student, days_ago: float) -> int:
    """Attestation (délai 8 jours) soumise `days_ago` jours avant NOW."""
    return bll_requests.submit_request(repo, student, 2, None, now=NOW - timedelta(days=days_ago), card=card_upload()).id


def _advance(repo, agent, request_id, steps, at):
    for step in steps:
        bll_lifecycle.advance_request(repo, agent, request_id, step, now=at)


def test_counts_delays_blocked_and_to_take(repo, student, agent):
    fresh = _submit(repo, student, 1)          # Soumise, échéance dans 7 jours
    urgent = _submit(repo, student, 7)         # Soumise, échéance dans 24 h → à prendre en charge
    blocked = _submit(repo, student, 10)       # Reçue, échéance dépassée → bloquée
    _advance(repo, agent, blocked, ["recue"], NOW - timedelta(days=9))
    ready = _submit(repo, student, 20)         # Prête 4 jours après la soumission
    _advance(repo, agent, ready, ["recue", "en_traitement", "prete"], NOW - timedelta(days=16))
    old = _submit(repo, student, 40)           # Remise, prête 6 jours après la soumission
    _advance(repo, agent, old, ["recue", "en_traitement", "prete"], NOW - timedelta(days=34))
    _advance(repo, agent, old, ["remise"], NOW - timedelta(days=33))

    board = bll_dashboard.build_dashboard(repo, agent, NOW)
    assert board.total == 5
    assert (board.by_status[S.SOUMISE], board.by_status[S.RECUE], board.by_status[S.PRETE], board.by_status[S.REMISE]) == (2, 1, 1, 1)
    assert board.by_status[S.REJETEE] == 0
    assert (board.last_7_days, board.last_30_days) == (2, 4)
    assert board.average_days_to_ready == 5.0
    assert [v.request.id for v in board.blocked] == [blocked]
    assert [v.request.id for v in board.to_take] == [urgent]
    assert fresh not in [v.request.id for v in board.to_take]


def test_empty_service(repo, responsable):
    board = bll_dashboard.build_dashboard(repo, responsable, NOW)
    assert (board.total, board.average_days_to_ready, board.blocked, board.to_take) == (0, None, [], [])
    assert set(board.by_status.values()) == {0}


def test_students_never_see_the_dashboard(repo, student):
    with pytest.raises(ForbiddenError):
        bll_dashboard.build_dashboard(repo, student)


def test_api(repo, student, agent, responsable):
    bll_requests.submit_request(repo, student, 2, None, now=datetime.now(UTC) - timedelta(days=9), card=card_upload())
    assert client.get("/api/v1/dashboard").status_code == 401
    assert client.get("/api/v1/dashboard", headers=auth_headers(student)).status_code == 403
    for who in (agent, responsable):
        body = client.get("/api/v1/dashboard", headers=auth_headers(who)).json()
        # La demande en retard est expirée avant le calcul (US-017).
        assert body["total"] == 1 and body["by_status"]["expiree"] == 1 and body["by_status"]["soumise"] == 0
        assert body["to_take"] == [] and body["blocked"] == []
