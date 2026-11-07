from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_lifecycle, bll_notifications, bll_requests
from app.core.config import settings
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus, Role
from app.entities.ent_request import Request, RequestView
from app.main import app
from tests.conftest import PDF, auth_headers, card_upload
from tests.unit.test_notifications import capture  # noqa: F401 — fixture partagée

client = TestClient(app)
S = RequestStatus
BASE = settings.frontend_url.rstrip("/")


def _view(email="joas@exemple.com", request_id=42):
    now = datetime(2026, 11, 6, tzinfo=UTC)
    request = Request(request_id, "FDS-JO-20261106-001", 1, 2, S.SOUMISE, None, now, now)
    return RequestView(request, "Joas", "Pierre", "Attestation", email)


@pytest.mark.parametrize("status", list(S))
def test_every_email_links_to_the_request_itself(status):
    email = bll_notifications.status_email(_view(), status, "Carte illisible")
    assert f"{BASE}/mes-demandes?demande=42" in email.body


@pytest.mark.parametrize("status", [S.REJETEE, S.EXPIREE])
def test_rejected_and_expired_offer_a_new_request(status):
    assert f"{BASE}/nouvelle-demande" in bll_notifications.status_email(_view(), status, "Motif").body


def test_rejected_keeps_the_reason_and_ready_says_what_to_bring():
    assert "Motif : Carte illisible" in bll_notifications.status_email(_view(), S.REJETEE, "Carte illisible").body
    ready = bll_notifications.status_email(_view(), S.PRETE).body
    assert "carte d'étudiant" in ready and "FDS-JO-20261106-001" in ready
    assert "nouvelle-demande" not in ready


def test_final_document_email():
    email = bll_notifications.final_document_email(_view())
    assert email.subject == "FDS Admin — FDS-JO-20261106-001 : document final disponible"
    assert f"{BASE}/mes-demandes?demande=42" in email.body
    assert bll_notifications.final_document_email(_view(email="")) is None


def test_upload_of_final_document_emails_the_student(db_session, student, agent, capture):  # noqa: F811
    repo = RequestRepository(db_session)
    request_id = bll_requests.submit_request(repo, student, 2, None, card=card_upload()).id
    for step in ("recue", "en_traitement", "prete"):
        bll_lifecycle.advance_request(repo, agent, request_id, step)
    capture.sent.clear()
    response = client.post(
        f"/api/v1/requests/{request_id}/final-document",
        files={"file": ("releve.pdf", PDF, "application/pdf")},
        headers=auth_headers(agent),
    )
    assert response.status_code == 201
    assert [e.subject.rsplit(" : ", 1)[1] for e in capture.sent] == ["document final disponible"]
    assert all("%PDF" not in e.body for e in capture.sent)


def test_refused_upload_sends_nothing(db_session, student, agent, capture):  # noqa: F811
    repo = RequestRepository(db_session)
    request_id = bll_requests.submit_request(repo, student, 2, None, card=card_upload()).id
    capture.sent.clear()
    response = client.post(
        f"/api/v1/requests/{request_id}/final-document",
        files={"file": ("releve.pdf", PDF, "application/pdf")},
        headers=auth_headers(agent),
    )
    assert response.status_code == 409
    assert capture.sent == []
