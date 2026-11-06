import pytest
from fastapi.testclient import TestClient

from app.bll import bll_lifecycle, bll_requests
from app.core.exceptions import ForbiddenError, RequestLockedError, RequestNotFoundError, StudyYearRequiredError, TooManyFilesError
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import AttachmentKind, RequestStatus
from app.entities.ent_request import Upload
from app.main import app
from tests.conftest import PDF, PNG, auth_headers, card_files, card_upload

S = RequestStatus
client = TestClient(app)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _submit(repo, student, type_id=2, year=None):
    return bll_requests.submit_request(repo, student, type_id, year, card=card_upload(), attachments=[Upload("a.pdf", PDF)])


def test_modify_keeps_the_ticket_and_logs_history(repo, student):
    created = _submit(repo, student)
    bll_requests.modify_request(repo, student, created.id, 1, "MPC-II")
    detail = bll_lifecycle.get_request_detail(repo, student, created.id)
    assert detail.view.request.ticket == created.ticket
    assert detail.view.request.document_type_id == 1 and detail.view.request.study_year == "MPC-II"
    assert detail.view.request.status is S.SOUMISE
    last = detail.history[-1]
    assert (last.old_status, last.new_status, last.author_id) == (S.SOUMISE, S.SOUMISE, student.id)


def test_modify_replaces_card_and_pieces(repo, student):
    created = _submit(repo, student)
    bll_requests.modify_request(repo, student, created.id, 2, None, card=Upload("nouvelle.png", PNG),
                                attachments=[Upload("b.pdf", PDF), Upload("c.pdf", PDF)])
    names = [(a.kind, a.filename) for a in bll_lifecycle.get_request_detail(repo, student, created.id).attachments]
    assert names == [(AttachmentKind.CARTE, "nouvelle.png"), (AttachmentKind.JUSTIFICATIF, "b.pdf"), (AttachmentKind.JUSTIFICATIF, "c.pdf")]


def test_modify_without_files_keeps_them(repo, student):
    created = _submit(repo, student)
    bll_requests.modify_request(repo, student, created.id, 3, None)
    assert len(bll_lifecycle.get_request_detail(repo, student, created.id).attachments) == 2


def test_modify_applies_the_same_rules(repo, student):
    created = _submit(repo, student)
    with pytest.raises(StudyYearRequiredError):
        bll_requests.modify_request(repo, student, created.id, 1, None)
    with pytest.raises(TooManyFilesError):
        bll_requests.modify_request(repo, student, created.id, 2, None, attachments=[Upload("p.pdf", PDF)] * 5)


def test_cancel_makes_it_final(repo, student):
    created = _submit(repo, student)
    bll_requests.cancel_request(repo, student, created.id)
    detail = bll_lifecycle.get_request_detail(repo, student, created.id)
    assert detail.view.request.status is S.ANNULEE and detail.history[-1].author_id == student.id


def test_nothing_changes_once_received(repo, student, agent):
    created = _submit(repo, student)
    bll_lifecycle.advance_request(repo, agent, created.id, "recue")
    with pytest.raises(RequestLockedError):
        bll_requests.modify_request(repo, student, created.id, 3, None)
    with pytest.raises(RequestLockedError):
        bll_requests.cancel_request(repo, student, created.id)


def test_only_the_owner(repo, student, other_student, agent):
    created = _submit(repo, student)
    with pytest.raises(RequestNotFoundError):
        bll_requests.cancel_request(repo, other_student, created.id)
    with pytest.raises(ForbiddenError):
        bll_requests.cancel_request(repo, agent, created.id)
    with pytest.raises(RequestNotFoundError):
        bll_requests.modify_request(repo, student, 99999, 2, None)


def test_can_edit(student, other_student, agent):
    assert bll_requests.can_edit(student, student.id, S.SOUMISE)
    assert not bll_requests.can_edit(student, student.id, S.RECUE)
    assert not bll_requests.can_edit(other_student, student.id, S.SOUMISE)
    assert not bll_requests.can_edit(agent, student.id, S.SOUMISE)


class _Repo:
    """La demande change de statut entre la lecture et l'écriture."""

    def __init__(self, view):
        self.view = view

    def get_view(self, _):
        return self.view

    def get_document_type(self, _):
        from app.entities.ent_request import DocumentType

        return DocumentType(id=2, label="A", delay_days=8, requires_study_year=False, active=True)

    def update_submitted(self, *args, **kwargs):
        return False

    def change_status(self, *args, **kwargs):
        return False


def test_concurrent_changes_are_409(repo, student):
    created = _submit(repo, student)
    view = bll_lifecycle.get_request_detail(repo, student, created.id).view
    with pytest.raises(RequestLockedError):
        bll_requests.modify_request(_Repo(view), student, created.id, 2, None)
    with pytest.raises(RequestLockedError):
        bll_requests.cancel_request(_Repo(view), student, created.id)


# --- API ---


def _api_submit(student) -> int:
    return client.post("/api/v1/requests", data={"document_type_id": "2"}, files=card_files(), headers=auth_headers(student)).json()["id"]


def test_api_modify_and_cancel(student, agent):
    request_id = _api_submit(student)
    mine = client.get("/api/v1/my-requests", headers=auth_headers(student)).json()[0]
    assert mine["can_edit"] is True
    modified = client.patch(f"/api/v1/requests/{request_id}", data={"document_type_id": "1", "study_year": "MPC-I"}, headers=auth_headers(student))
    assert modified.status_code == 200 and modified.json()["study_year"] == "MPC-I"
    cancelled = client.post(f"/api/v1/requests/{request_id}/cancel", headers=auth_headers(student))
    assert cancelled.status_code == 200 and cancelled.json()["status"] == "annulee" and cancelled.json()["can_edit"] is False
    again = client.post(f"/api/v1/requests/{request_id}/cancel", headers=auth_headers(student))
    assert again.status_code == 409
    assert again.json() == {"detail": "Une demande ne se modifie ou ne s'annule que tant qu'elle est Soumise."}


@pytest.mark.parametrize(("who", "code"), [("other", 404), ("agent", 403), (None, 401)])
def test_api_cancel_rights(student, other_student, agent, who, code):
    request_id = _api_submit(student)
    headers = {"other": auth_headers(other_student), "agent": auth_headers(agent), None: {}}[who]
    assert client.post(f"/api/v1/requests/{request_id}/cancel", headers=headers).status_code == code
