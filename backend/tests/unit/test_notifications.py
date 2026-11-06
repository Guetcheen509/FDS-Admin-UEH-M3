from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_notifications
from app.dal.dal_email import get_email_sender
from app.entities.ent_reference import RequestStatus, Role
from app.entities.ent_request import Request, RequestView
from app.main import app
from tests.conftest import auth_headers, card_files

S = RequestStatus
NOW = datetime(2026, 11, 6, 17, tzinfo=UTC)


def _view(email="joas@exemple.com"):
    request = Request(
        id=1, ticket="FDS-JO-20261106-001", student_id=1, document_type_id=1, status=S.SOUMISE,
        study_year="MPC-II", submitted_at=NOW, expected_expiry_at=NOW,
    )
    return RequestView(request=request, student_first_name="Joas", student_last_name="Noël",
                       document_type_label="Relevé de notes", student_email=email)


@pytest.mark.parametrize("status", list(S))
def test_every_status_has_an_email(status):
    email = bll_notifications.status_email(_view(), status, "Carte illisible")
    assert email.to == "joas@exemple.com"
    assert email.subject == f"FDS Admin — FDS-JO-20261106-001 : {bll_notifications.STATUS_LABEL[status]}"
    assert "Bonjour Joas" in email.body and "Relevé de notes" in email.body
    assert "http://localhost:5173/mes-demandes" in email.body


def test_ready_email_says_what_to_bring():
    body = bll_notifications.status_email(_view(), S.PRETE).body
    assert "carte d'étudiant" in body and "FDS-JO-20261106-001" in body


def test_rejected_email_carries_the_reason():
    body = bll_notifications.status_email(_view(), S.REJETEE, "Carte illisible").body
    assert "Motif : Carte illisible" in body and "nouvelle demande" in body


def test_no_address_no_email():
    assert bll_notifications.status_email(_view(email=""), S.RECUE) is None


# --- API : un e-mail par événement, en arrière-plan ---


class _Capture:
    def __init__(self):
        self.sent = []

    def send(self, email):
        self.sent.append(email)


@pytest.fixture
def capture():
    sender = _Capture()
    app.dependency_overrides[get_email_sender] = lambda: sender
    yield sender
    app.dependency_overrides.pop(get_email_sender, None)


def test_submission_and_each_transition_send_one_email(student, agent, capture):
    client = TestClient(app)
    request_id = client.post("/api/v1/requests", data={"document_type_id": "1", "study_year": "MPC-II"},
                             files=card_files(), headers=auth_headers(student)).json()["id"]
    for step in ("recue", "en_traitement", "prete", "remise"):
        assert client.patch(f"/api/v1/requests/{request_id}/status", json={"status": step}, headers=auth_headers(agent)).status_code == 200
    assert [e.to for e in capture.sent] == ["etudiant@exemple.com"] * 5
    assert [e.subject.rsplit(" : ", 1)[1] for e in capture.sent] == ["Soumise", "Reçue", "En traitement", "Prête", "Remise"]


def test_refused_transition_sends_nothing(student, agent, capture):
    client = TestClient(app)
    request_id = client.post("/api/v1/requests", data={"document_type_id": "2"}, files=card_files(),
                             headers=auth_headers(student)).json()["id"]
    capture.sent.clear()
    assert client.patch(f"/api/v1/requests/{request_id}/status", json={"status": "remise"}, headers=auth_headers(agent)).status_code == 409
    assert capture.sent == []


def test_no_file_content_in_emails(student, agent, capture):
    client = TestClient(app)
    client.post("/api/v1/requests", data={"document_type_id": "2"}, files=card_files(), headers=auth_headers(student))
    assert all("%PDF" not in e.body for e in capture.sent)
