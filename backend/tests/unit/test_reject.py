import pytest
from fastapi.testclient import TestClient

from app.bll import bll_lifecycle, bll_requests
from app.core.exceptions import (
    ForbiddenError,
    RejectionReasonRequiredError,
    RejectionReasonTooLongError,
    RequestNotFoundError,
    TransitionNotAllowedError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus, Role
from app.main import app
from tests.conftest import auth_headers, card_files, card_upload

client = TestClient(app)
S = RequestStatus


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _at(repo, student, agent, status: str):
    created = bll_requests.submit_request(repo, student, 2, None, card=card_upload())
    for step in ("recue", "en_traitement", "prete", "remise"):
        if status == "soumise":
            break
        bll_lifecycle.advance_request(repo, agent, created.id, step)
        if step == status:
            break
    return created.id


@pytest.mark.parametrize("status", ["recue", "en_traitement"])
def test_agent_rejects_with_reason(repo, student, agent, status):
    request_id = _at(repo, student, agent, status)
    detail = bll_lifecycle.reject_request(repo, agent, request_id, "  Carte   illisible  ")
    assert detail.view.request.status is S.REJETEE
    assert detail.view.request.rejection_reason == "Carte illisible"
    last = detail.history[-1]
    assert (last.old_status.value, last.new_status, last.author_id) == (status, S.REJETEE, agent.id)
    assert detail.next_status is None


@pytest.mark.parametrize("status", ["soumise", "prete", "remise"])
def test_reject_is_refused_from_other_statuses(repo, student, agent, status):
    request_id = _at(repo, student, agent, status)
    with pytest.raises(TransitionNotAllowedError, match="Reçue ou En traitement"):
        bll_lifecycle.reject_request(repo, agent, request_id, "Motif")


def test_rejected_is_final(repo, student, agent):
    request_id = _at(repo, student, agent, "recue")
    bll_lifecycle.reject_request(repo, agent, request_id, "Motif")
    with pytest.raises(TransitionNotAllowedError):
        bll_lifecycle.reject_request(repo, agent, request_id, "Encore")
    with pytest.raises(TransitionNotAllowedError):
        bll_lifecycle.advance_request(repo, agent, request_id, "en_traitement")


@pytest.mark.parametrize("reason", [None, "", "   "])
def test_reason_is_required(repo, student, agent, reason):
    request_id = _at(repo, student, agent, "recue")
    with pytest.raises(RejectionReasonRequiredError):
        bll_lifecycle.reject_request(repo, agent, request_id, reason)


def test_reason_is_limited_to_500_characters(repo, student, agent):
    request_id = _at(repo, student, agent, "recue")
    with pytest.raises(RejectionReasonTooLongError):
        bll_lifecycle.reject_request(repo, agent, request_id, "x" * 501)


def test_only_the_agent_rejects(repo, student, agent, responsable):
    request_id = _at(repo, student, agent, "recue")
    for actor in (student, responsable):
        with pytest.raises(ForbiddenError):
            bll_lifecycle.reject_request(repo, actor, request_id, "Motif")
    with pytest.raises(RequestNotFoundError):
        bll_lifecycle.reject_request(repo, agent, 99999, "Motif")


def test_can_reject(agent, responsable, student):
    assert bll_lifecycle.can_reject(agent, S.RECUE) and bll_lifecycle.can_reject(agent, S.EN_TRAITEMENT)
    assert not bll_lifecycle.can_reject(agent, S.SOUMISE) and not bll_lifecycle.can_reject(agent, S.PRETE)
    assert not bll_lifecycle.can_reject(responsable, S.RECUE) and not bll_lifecycle.can_reject(student, S.RECUE)


class _Repo:
    def __init__(self, view):
        self.view = view

    def get_view(self, _):
        return self.view

    def change_status(self, *args, **kwargs):
        return False


def test_concurrent_reject_is_refused(repo, student, agent):
    request_id = _at(repo, student, agent, "recue")
    view = bll_lifecycle.get_request_detail(repo, agent, request_id).view
    with pytest.raises(TransitionNotAllowedError, match="quelqu'un d'autre"):
        bll_lifecycle.reject_request(_Repo(view), agent, request_id, "Motif")


# --- API ---


def _submit(student) -> int:
    return client.post("/api/v1/requests", data={"document_type_id": "2"}, files=card_files(), headers=auth_headers(student)).json()["id"]


def test_api_reject_and_student_sees_the_reason(student, agent):
    request_id = _submit(student)
    client.patch(f"/api/v1/requests/{request_id}/status", json={"status": "recue"}, headers=auth_headers(agent))
    listed = client.get("/api/v1/requests", headers=auth_headers(agent)).json()[0]
    assert listed["can_reject"] is True
    response = client.post(f"/api/v1/requests/{request_id}/reject", json={"reason": "Carte illisible"}, headers=auth_headers(agent))
    assert response.status_code == 200
    assert response.json()["status"] == "rejetee" and response.json()["can_reject"] is False
    mine = client.get("/api/v1/my-requests", headers=auth_headers(student)).json()[0]
    assert (mine["status"], mine["rejection_reason"], mine["can_reject"]) == ("rejetee", "Carte illisible", False)


@pytest.mark.parametrize(
    ("who", "body", "code"),
    [("agent", {"reason": " "}, 422), ("agent", {}, 422), ("student", {"reason": "x"}, 403), ("responsable", {"reason": "x"}, 403), (None, {"reason": "x"}, 401)],
)
def test_api_reject_errors(student, agent, responsable, who, body, code):
    request_id = _submit(student)
    client.patch(f"/api/v1/requests/{request_id}/status", json={"status": "recue"}, headers=auth_headers(agent))
    headers = auth_headers({"student": student, "agent": agent, "responsable": responsable}[who]) if who else {}
    assert client.post(f"/api/v1/requests/{request_id}/reject", json=body, headers=headers).status_code == code


def test_api_reject_from_soumise_is_409(student, agent):
    request_id = _submit(student)
    response = client.post(f"/api/v1/requests/{request_id}/reject", json={"reason": "Motif"}, headers=auth_headers(agent))
    assert response.status_code == 409
