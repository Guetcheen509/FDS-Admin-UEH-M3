from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.bll import bll_cron, bll_lifecycle, bll_requests
from app.core.config import settings
from app.core.exceptions import CronNotConfiguredError, CronTokenInvalidError
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus
from app.main import app
from tests.conftest import auth_headers, card_upload
from tests.unit.test_notifications import capture  # noqa: F401 — fixture partagée

client = TestClient(app)
S = RequestStatus


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _submit(repo, student, days_ago: int) -> int:
    """Une demande d'attestation (délai 8 jours) soumise il y a `days_ago` jours."""
    return bll_requests.submit_request(
        repo, student, 2, None, now=datetime.now(UTC) - timedelta(days=days_ago), card=card_upload()
    ).id


def test_overdue_submitted_request_expires_and_loses_its_card(repo, student, db_session):
    late = _submit(repo, student, 9)
    on_time = _submit(repo, student, 2)
    expired = bll_lifecycle.expire_overdue(repo)
    assert [v.request.id for v in expired] == [late]
    assert expired[0].request.status is S.EXPIREE
    assert repo.get_view(on_time).request.status is S.SOUMISE
    left = db_session.execute(text("SELECT content FROM attachments WHERE request_id = :r"), {"r": late}).scalar()
    assert left is None
    last = repo.history(late)[-1]
    assert (last.new_status, last.author_role) == (S.EXPIREE, None)


def test_deadline_is_inclusive(repo, student):
    request_id = _submit(repo, student, 8)
    deadline = repo.get_view(request_id).request.expected_expiry_at
    assert bll_lifecycle.expire_overdue(repo, deadline - timedelta(seconds=1)) == []
    assert len(bll_lifecycle.expire_overdue(repo, deadline)) == 1


@pytest.mark.parametrize("steps", [["recue"], ["recue", "en_traitement"], ["recue", "en_traitement", "prete"]])
def test_received_requests_never_expire(repo, student, agent, steps):
    request_id = _submit(repo, student, 30)
    for step in steps:
        bll_lifecycle.advance_request(repo, agent, request_id, step)
    assert bll_lifecycle.expire_overdue(repo) == []
    assert repo.get_view(request_id).request.status.value == steps[-1]


def test_expiring_twice_does_nothing_more(repo, student):
    _submit(repo, student, 10)
    assert len(bll_lifecycle.expire_overdue(repo)) == 1
    assert bll_lifecycle.expire_overdue(repo) == []


def test_cron_token_rules():
    with pytest.raises(CronNotConfiguredError):
        bll_cron.check_cron_token("x", None)
    with pytest.raises(CronTokenInvalidError):
        bll_cron.check_cron_token(None, "secret")
    with pytest.raises(CronTokenInvalidError):
        bll_cron.check_cron_token("faux", "secret")
    bll_cron.check_cron_token("secret", "secret")


# --- API ---


@pytest.fixture
def cron_token(monkeypatch):
    monkeypatch.setattr(settings, "cron_token", "jeton-de-test-cron")
    return "jeton-de-test-cron"


def test_internal_route_expires_and_emails_once(repo, student, cron_token, capture):  # noqa: F811
    _submit(repo, student, 9)
    capture.sent.clear()
    response = client.post("/api/v1/internal/expire", headers={"X-Cron-Token": cron_token})
    assert response.status_code == 200 and response.json() == {"expired": 1}
    assert [e.subject.rsplit(" : ", 1)[1] for e in capture.sent] == ["Expirée"]
    again = client.post("/api/v1/internal/expire", headers={"X-Cron-Token": cron_token})
    assert again.json() == {"expired": 0}
    assert len(capture.sent) == 1


def test_internal_route_refuses_bad_or_missing_token(cron_token):
    assert client.post("/api/v1/internal/expire").status_code == 401
    assert client.post("/api/v1/internal/expire", headers={"X-Cron-Token": "faux"}).status_code == 401


def test_internal_route_closed_without_configuration(monkeypatch):
    monkeypatch.setattr(settings, "cron_token", None)
    assert client.post("/api/v1/internal/expire", headers={"X-Cron-Token": "x"}).status_code == 503


def test_reading_expires_before_showing(repo, student, capture):  # noqa: F811
    request_id = _submit(repo, student, 9)
    capture.sent.clear()
    mine = client.get("/api/v1/my-requests", headers=auth_headers(student)).json()
    assert [r["status"] for r in mine] == ["expiree"]
    detail = client.get(f"/api/v1/requests/{request_id}", headers=auth_headers(student)).json()
    assert detail["history"][-1] == {**detail["history"][-1], "new_status": "expiree", "author_role": "systeme"}
    assert [e.subject.rsplit(" : ", 1)[1] for e in capture.sent] == ["Expirée"]


def test_staff_queue_never_shows_an_overdue_submitted_request(repo, student, agent):
    _submit(repo, student, 9)
    queue = client.get("/api/v1/requests?status=soumise", headers=auth_headers(agent)).json()
    assert queue == []
