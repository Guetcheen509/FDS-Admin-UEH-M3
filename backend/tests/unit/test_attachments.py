import pytest
from fastapi.testclient import TestClient

from app.bll import bll_attachments, bll_lifecycle, bll_requests
from app.core.exceptions import (
    AttachmentDeletedError,
    AttachmentNotFoundError,
    EmptyFileError,
    FileTooLargeError,
    RequestNotFoundError,
    StudentCardRequiredError,
    TooManyFilesError,
    UnsupportedFileTypeError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import AttachmentKind
from app.entities.ent_request import Upload
from app.main import app
from tests.conftest import JPG, PDF, PNG, auth_headers, card_files, card_upload

client = TestClient(app)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


@pytest.mark.parametrize(("content", "expected"), [(PDF, "application/pdf"), (PNG, "image/png"), (JPG, "image/jpeg")])
def test_type_comes_from_the_signature(content, expected):
    assert bll_attachments.detect_content_type(content) == expected


@pytest.mark.parametrize("content", [b"MZ\x90\x00 executable", b"<html>", b"GIF89a"])
def test_other_contents_are_refused_whatever_the_name(content):
    with pytest.raises(UnsupportedFileTypeError):
        bll_attachments.check_upload(Upload(filename="carte.pdf", content=content), AttachmentKind.CARTE)


@pytest.mark.parametrize(
    ("given", "expected"),
    [("../../etc/passwd.pdf", "passwd.pdf"), ("C:\\dossier\\carte.png", "carte.png"), ("", "fichier"), ("a\x00b.pdf", "ab.pdf"), ("x" * 300, "x" * 200)],
)
def test_filenames_are_cleaned(given, expected):
    assert bll_attachments.clean_filename(given) == expected


def test_card_is_required():
    with pytest.raises(StudentCardRequiredError):
        bll_attachments.check_uploads(None, [])


def test_empty_and_too_large_files_are_refused():
    with pytest.raises(EmptyFileError):
        bll_attachments.check_uploads(Upload("carte.pdf", b""), [])
    with pytest.raises(FileTooLargeError):
        bll_attachments.check_uploads(Upload("carte.pdf", PDF + b"0" * (4 * 1024 * 1024)), [])


def test_at_most_five_files():
    bll_attachments.check_uploads(card_upload(), [Upload("p.pdf", PDF)] * 4)
    with pytest.raises(TooManyFilesError):
        bll_attachments.check_uploads(card_upload(), [Upload("p.pdf", PDF)] * 5)


def test_submit_stores_card_and_attachments(repo, student, agent):
    created = bll_requests.submit_request(repo, student, 2, None, card=card_upload(), attachments=[Upload("releve.png", PNG)])
    detail = bll_lifecycle.get_request_detail(repo, agent, created.id)
    assert [(a.kind, a.filename, a.content_type, a.size) for a in detail.attachments] == [
        (AttachmentKind.CARTE, "carte.pdf", "application/pdf", len(PDF)),
        (AttachmentKind.JUSTIFICATIF, "releve.png", "image/png", len(PNG)),
    ]
    first = detail.attachments[0]
    assert bll_attachments.read_attachment(repo, agent, created.id, first.id).content == PDF


def test_submit_without_card_stores_nothing(repo, student, db_session):
    from sqlalchemy import text

    with pytest.raises(StudentCardRequiredError):
        bll_requests.submit_request(repo, student, 2, None)
    assert db_session.execute(text("SELECT count(*) FROM requests")).scalar() == 0


def test_attachment_access_follows_the_request(repo, student, other_student, responsable):
    created = bll_requests.submit_request(repo, student, 2, None, card=card_upload())
    card_id = bll_lifecycle.get_request_detail(repo, student, created.id).attachments[0].id
    assert bll_attachments.read_attachment(repo, responsable, created.id, card_id).content == PDF
    with pytest.raises(RequestNotFoundError):
        bll_attachments.read_attachment(repo, other_student, created.id, card_id)
    with pytest.raises(AttachmentNotFoundError):
        bll_attachments.read_attachment(repo, student, created.id, 99999)


def test_deleted_attachment_is_410(repo, student, db_session):
    from sqlalchemy import text

    created = bll_requests.submit_request(repo, student, 2, None, card=card_upload())
    db_session.execute(text("UPDATE attachments SET content = NULL, deleted_at = '2026-11-06 12:00:00'"))
    db_session.commit()
    card_id = bll_lifecycle.get_request_detail(repo, student, created.id).attachments[0].id
    with pytest.raises(AttachmentDeletedError, match="06/11/2026"):
        bll_attachments.read_attachment(repo, student, created.id, card_id)


# --- API ---


def test_api_submit_with_files_then_download(student, agent):
    response = client.post(
        "/api/v1/requests", data={"document_type_id": "2"}, files=card_files([("piece.jpg", JPG)]), headers=auth_headers(student)
    )
    assert response.status_code == 201
    request_id = response.json()["id"]
    detail = client.get(f"/api/v1/requests/{request_id}", headers=auth_headers(agent)).json()
    assert [a["kind"] for a in detail["attachments"]] == ["carte", "justificatif"]
    card = detail["attachments"][0]
    got = client.get(f"/api/v1/requests/{request_id}/attachments/{card['id']}", headers=auth_headers(agent))
    assert got.status_code == 200 and got.content == PDF
    assert got.headers["content-type"] == "application/pdf"
    assert got.headers["cache-control"] == "no-store"
    assert got.headers["x-content-type-options"] == "nosniff"


@pytest.mark.parametrize(
    ("files", "message"),
    [
        ([], "Joignez une copie de votre carte d'étudiant."),
        ([("card", ("carte.pdf", b"pas un pdf", "application/pdf"))], "Seuls les fichiers PDF, JPG et PNG sont acceptés."),
        ([("card", ("carte.pdf", b"", "application/pdf"))], "Un des fichiers est vide."),
    ],
)
def test_api_file_errors_are_422(student, files, message):
    response = client.post("/api/v1/requests", data={"document_type_id": "2"}, files=files or None, headers=auth_headers(student))
    assert response.status_code == 422
    assert response.json() == {"detail": message}


def test_api_attachment_rights(student, other_student):
    request_id = client.post(
        "/api/v1/requests", data={"document_type_id": "2"}, files=card_files(), headers=auth_headers(student)
    ).json()["id"]
    card_id = client.get(f"/api/v1/requests/{request_id}", headers=auth_headers(student)).json()["attachments"][0]["id"]
    url = f"/api/v1/requests/{request_id}/attachments/{card_id}"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=auth_headers(other_student)).status_code == 404
    assert client.get(url, headers=auth_headers(student)).status_code == 200
