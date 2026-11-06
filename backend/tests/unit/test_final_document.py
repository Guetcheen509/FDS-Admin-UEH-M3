import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.bll import bll_attachments, bll_lifecycle, bll_requests
from app.core.exceptions import (
    EmptyFileError,
    FileTooLargeError,
    FinalDocumentNotPdfError,
    ForbiddenError,
    RequestNotFoundError,
    TransitionNotAllowedError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import MAX_ATTACHMENT_BYTES, RequestStatus, Role
from app.entities.ent_request import Upload
from app.main import app
from tests.conftest import PDF, PNG, auth_headers, card_upload

client = TestClient(app)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _ready(repo, student, agent) -> int:
    request_id = bll_requests.submit_request(repo, student, 2, None, card=card_upload()).id
    for step in ("recue", "en_traitement", "prete"):
        bll_lifecycle.advance_request(repo, agent, request_id, step)
    return request_id


def _finals(db_session, request_id):
    return db_session.execute(
        text("SELECT filename FROM attachments WHERE request_id = :r AND kind = 'document_final'"), {"r": request_id}
    ).scalars().all()


def test_agent_uploads_and_a_second_upload_replaces_the_first(repo, student, agent, db_session):
    request_id = _ready(repo, student, agent)
    bll_attachments.upload_final_document(repo, agent, request_id, Upload("releve.pdf", PDF))
    bll_attachments.upload_final_document(repo, agent, request_id, Upload("releve-corrige.pdf", PDF))
    assert _finals(db_session, request_id) == ["releve-corrige.pdf"]
    assert repo.get_view(request_id).request.status is RequestStatus.PRETE


@pytest.mark.parametrize("steps", [[], ["recue"], ["recue", "en_traitement"]])
def test_only_on_a_ready_request(repo, student, agent, steps):
    request_id = bll_requests.submit_request(repo, student, 2, None, card=card_upload()).id
    for step in steps:
        bll_lifecycle.advance_request(repo, agent, request_id, step)
    with pytest.raises(TransitionNotAllowedError, match="Prête"):
        bll_attachments.upload_final_document(repo, agent, request_id, Upload("r.pdf", PDF))


def test_not_after_remise(repo, student, agent):
    request_id = _ready(repo, student, agent)
    bll_lifecycle.advance_request(repo, agent, request_id, "remise")
    with pytest.raises(TransitionNotAllowedError):
        bll_attachments.upload_final_document(repo, agent, request_id, Upload("r.pdf", PDF))


@pytest.mark.parametrize("upload, error", [
    (Upload("image.png", PNG), FinalDocumentNotPdfError),
    (Upload("vide.pdf", b""), EmptyFileError),
    (Upload("gros.pdf", PDF + b"0" * MAX_ATTACHMENT_BYTES), FileTooLargeError),
    (None, EmptyFileError),
])
def test_file_rules(repo, student, agent, upload, error):
    request_id = _ready(repo, student, agent)
    with pytest.raises(error):
        bll_attachments.upload_final_document(repo, agent, request_id, upload)


@pytest.mark.parametrize("who", ["student", "responsable"])
def test_only_the_agent_uploads(repo, student, agent, request, who):
    request_id = _ready(repo, student, agent)
    with pytest.raises(ForbiddenError):
        bll_attachments.upload_final_document(repo, request.getfixturevalue(who), request_id, Upload("r.pdf", PDF))


def test_unknown_request(repo, agent):
    with pytest.raises(RequestNotFoundError):
        bll_attachments.upload_final_document(repo, agent, 999, Upload("r.pdf", PDF))


def test_can_upload_final(agent, responsable):
    assert bll_attachments.can_upload_final(agent, RequestStatus.PRETE)
    assert not bll_attachments.can_upload_final(agent, RequestStatus.REMISE)
    assert not bll_attachments.can_upload_final(responsable, RequestStatus.PRETE)


def test_final_document_survives_remise_but_the_card_does_not(repo, student, agent):
    request_id = _ready(repo, student, agent)
    bll_attachments.upload_final_document(repo, agent, request_id, Upload("releve.pdf", PDF))
    bll_lifecycle.advance_request(repo, agent, request_id, "remise")
    detail = bll_lifecycle.get_request_detail(repo, student, request_id)
    by_kind = {a.kind.value: a for a in detail.attachments}
    assert by_kind["carte"].deleted_at is not None
    final = by_kind["document_final"]
    assert final.deleted_at is None
    assert bll_attachments.read_attachment(repo, student, request_id, final.id).content == PDF


# --- API ---


def test_api_upload_and_student_download(repo, student, other_student, agent):
    request_id = _ready(repo, student, agent)
    detail = client.get(f"/api/v1/requests/{request_id}", headers=auth_headers(agent)).json()
    assert detail["can_upload_final"] is True
    response = client.post(
        f"/api/v1/requests/{request_id}/final-document",
        files={"file": ("releve.pdf", PDF, "application/pdf")},
        headers=auth_headers(agent),
    )
    assert response.status_code == 201
    final = next(a for a in response.json()["attachments"] if a["kind"] == "document_final")
    url = f"/api/v1/requests/{request_id}/attachments/{final['id']}"
    downloaded = client.get(url, headers=auth_headers(student))
    assert downloaded.status_code == 200 and downloaded.content == PDF
    assert client.get(url, headers=auth_headers(other_student)).status_code == 404
    assert client.get(f"/api/v1/requests/{request_id}", headers=auth_headers(student)).json()["can_upload_final"] is False


def test_api_errors(repo, student, agent):
    request_id = _ready(repo, student, agent)
    url = f"/api/v1/requests/{request_id}/final-document"
    assert client.post(url, files={"file": ("a.png", PNG, "image/png")}, headers=auth_headers(agent)).status_code == 422
    assert client.post(url, files={"file": ("a.pdf", PDF, "application/pdf")}, headers=auth_headers(student)).status_code == 403
    assert client.post(url, files={"file": ("a.pdf", PDF, "application/pdf")}).status_code == 401
    assert client.post("/api/v1/requests/999/final-document", files={"file": ("a.pdf", PDF, "application/pdf")}, headers=auth_headers(agent)).status_code == 404
