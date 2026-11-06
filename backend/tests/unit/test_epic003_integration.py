"""Assemblage de l'epic-003 : le rejet (US-012) et l'annulation (US-013) passent par
l'effacement des pièces (US-014) et l'e-mail de statut (US-015)."""

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from tests.conftest import auth_headers, card_files
from tests.unit.test_notifications import capture  # noqa: F401 — fixture partagée

client = TestClient(app)


def _submit(student) -> int:
    response = client.post("/api/v1/requests", data={"document_type_id": "2"}, files=card_files(), headers=auth_headers(student))
    return response.json()["id"]


def _personal_files_left(db_session, request_id: int) -> int:
    return db_session.execute(
        text("SELECT count(*) FROM attachments WHERE request_id = :r AND content IS NOT NULL"), {"r": request_id}
    ).scalar()


def test_reject_erases_the_card_and_emails_the_reason(student, agent, db_session, capture):  # noqa: F811
    request_id = _submit(student)
    client.patch(f"/api/v1/requests/{request_id}/status", json={"status": "recue"}, headers=auth_headers(agent))
    capture.sent.clear()
    response = client.post(f"/api/v1/requests/{request_id}/reject", json={"reason": "Carte illisible"}, headers=auth_headers(agent))
    assert response.status_code == 200
    assert response.json()["attachments"][0]["deleted_at"] is not None
    assert _personal_files_left(db_session, request_id) == 0
    assert len(capture.sent) == 1
    assert capture.sent[0].subject.endswith(": Rejetée")
    assert "Motif : Carte illisible" in capture.sent[0].body


def test_refused_reject_keeps_files_and_sends_nothing(student, agent, db_session, capture):  # noqa: F811
    request_id = _submit(student)
    capture.sent.clear()
    response = client.post(f"/api/v1/requests/{request_id}/reject", json={"reason": "Trop tôt"}, headers=auth_headers(agent))
    assert response.status_code == 409
    assert _personal_files_left(db_session, request_id) == 1
    assert capture.sent == []


def test_cancel_erases_the_card_and_emails_the_student(student, db_session, capture):  # noqa: F811
    request_id = _submit(student)
    capture.sent.clear()
    response = client.post(f"/api/v1/requests/{request_id}/cancel", headers=auth_headers(student))
    assert response.status_code == 200
    assert response.json()["status"] == "annulee"
    assert _personal_files_left(db_session, request_id) == 0
    assert [e.subject.rsplit(" : ", 1)[1] for e in capture.sent] == ["Annulée"]
