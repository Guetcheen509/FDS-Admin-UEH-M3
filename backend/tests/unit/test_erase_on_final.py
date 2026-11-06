import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.bll import bll_attachments, bll_lifecycle, bll_requests
from app.core.exceptions import AttachmentDeletedError
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import AttachmentKind, PERSONAL_ATTACHMENT_KINDS, RequestStatus
from app.entities.ent_request import Upload
from app.main import app
from tests.conftest import PDF, auth_headers, card_upload

S = RequestStatus


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


@pytest.mark.parametrize("status", [S.REMISE, S.REJETEE, S.ANNULEE, S.EXPIREE])
def test_final_statuses_erase_personal_files(status):
    assert bll_lifecycle.erase_on_entering(status) == PERSONAL_ATTACHMENT_KINDS


@pytest.mark.parametrize("status", [S.SOUMISE, S.RECUE, S.EN_TRAITEMENT, S.PRETE])
def test_other_statuses_erase_nothing(status):
    assert bll_lifecycle.erase_on_entering(status) == frozenset()


def _to_remise(repo, student, agent):
    created = bll_requests.submit_request(repo, student, 2, None, card=card_upload(), attachments=[Upload("p.pdf", PDF)])
    for step in ("recue", "en_traitement", "prete"):
        bll_lifecycle.advance_request(repo, agent, created.id, step)
    return created.id


def test_files_stay_until_the_final_status(repo, student, agent, db_session):
    request_id = _to_remise(repo, student, agent)
    assert db_session.execute(text("SELECT count(*) FROM attachments WHERE content IS NOT NULL")).scalar() == 2


def test_remise_erases_card_and_pieces_but_keeps_the_trace(repo, student, agent, db_session):
    request_id = _to_remise(repo, student, agent)
    bll_lifecycle.advance_request(repo, agent, request_id, "remise")
    rows = db_session.execute(text("SELECT kind, content, deleted_at, filename FROM attachments ORDER BY id")).all()
    assert [(r[0], r[1], r[2] is not None, r[3]) for r in rows] == [("carte", None, True, "carte.pdf"), ("justificatif", None, True, "p.pdf")]
    detail = bll_lifecycle.get_request_detail(repo, student, request_id)
    assert all(a.deleted_at is not None for a in detail.attachments)
    with pytest.raises(AttachmentDeletedError, match="supprimée le"):
        bll_attachments.read_attachment(repo, student, request_id, detail.attachments[0].id)


def test_final_document_is_never_erased(repo, student, agent, db_session):
    request_id = _to_remise(repo, student, agent)
    db_session.execute(
        text("INSERT INTO attachments (request_id, kind, filename, content_type, size, content, uploaded_at) "
             "VALUES (:r, 'document_final', 'releve.pdf', 'application/pdf', 10, :c, '2026-11-06')"),
        {"r": request_id, "c": PDF},
    )
    db_session.commit()
    bll_lifecycle.advance_request(repo, agent, request_id, "remise")
    kept = db_session.execute(text("SELECT content FROM attachments WHERE kind = 'document_final'")).scalar()
    assert kept == PDF


def test_api_deleted_piece_is_410(student, agent):
    client = TestClient(app)
    from tests.conftest import card_files

    request_id = client.post("/api/v1/requests", data={"document_type_id": "2"}, files=card_files(), headers=auth_headers(student)).json()["id"]
    for step in ("recue", "en_traitement", "prete", "remise"):
        client.patch(f"/api/v1/requests/{request_id}/status", json={"status": step}, headers=auth_headers(agent))
    card = client.get(f"/api/v1/requests/{request_id}", headers=auth_headers(student)).json()["attachments"][0]
    assert card["deleted_at"] is not None
    response = client.get(f"/api/v1/requests/{request_id}/attachments/{card['id']}", headers=auth_headers(student))
    assert response.status_code == 410
    assert "supprimée le" in response.json()["detail"]
