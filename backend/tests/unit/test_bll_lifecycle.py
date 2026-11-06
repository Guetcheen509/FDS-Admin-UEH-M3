from datetime import UTC, datetime

import pytest

from app.bll import bll_lifecycle, bll_requests
from app.core.exceptions import (
    ForbiddenError,
    InvalidStatusFilterError,
    RequestNotFoundError,
    TransitionNotAllowedError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus, Role
from tests.conftest import card_upload

S = RequestStatus
NOON_UTC = datetime(2026, 11, 5, 17, 0, tzinfo=UTC)
FORWARD = ("recue", "en_traitement", "prete", "remise")


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _submit(repo, student, document_type_id=2, study_year=None):
    return bll_requests.submit_request(repo, student, document_type_id, study_year, now=NOON_UTC, card=card_upload())


@pytest.mark.parametrize(
    ("current", "expected"),
    [
        (S.SOUMISE, S.RECUE),
        (S.RECUE, S.EN_TRAITEMENT),
        (S.EN_TRAITEMENT, S.PRETE),
        (S.PRETE, S.REMISE),
        (S.REMISE, None),
        (S.REJETEE, None),
        (S.ANNULEE, None),
        (S.EXPIREE, None),
    ],
)
def test_next_status(current, expected):
    assert bll_lifecycle.next_status(current) is expected


def test_only_the_agent_gets_a_next_status(agent, responsable, student):
    assert bll_lifecycle.next_status_for(agent, S.SOUMISE) is S.RECUE
    assert bll_lifecycle.next_status_for(responsable, S.SOUMISE) is None
    assert bll_lifecycle.next_status_for(student, S.SOUMISE) is None


def test_full_forward_chain_with_the_agent_as_author(repo, student, agent):
    created = _submit(repo, student)
    for target in FORWARD:
        detail = bll_lifecycle.advance_request(repo, agent, created.id, target, now=NOON_UTC)
        assert detail.view.request.status.value == target
    assert detail.next_status is None
    history = detail.history
    assert [(h.old_status, h.new_status) for h in history] == [
        (None, S.SOUMISE),
        (S.SOUMISE, S.RECUE),
        (S.RECUE, S.EN_TRAITEMENT),
        (S.EN_TRAITEMENT, S.PRETE),
        (S.PRETE, S.REMISE),
    ]
    assert history[0].author_id == student.id and history[0].author_role is Role.ETUDIANT
    assert all(h.author_id == agent.id and h.author_role is Role.AGENT for h in history[1:])


@pytest.mark.parametrize("target", ["en_traitement", "prete", "remise", "soumise", "rejetee"])
def test_skipping_or_going_back_is_refused(repo, student, agent, target):
    created = _submit(repo, student)
    with pytest.raises(TransitionNotAllowedError):
        bll_lifecycle.advance_request(repo, agent, created.id, target)
    assert bll_lifecycle.get_request_detail(repo, agent, created.id).view.request.status is S.SOUMISE


def test_finished_request_cannot_change(repo, student, agent):
    created = _submit(repo, student)
    for target in FORWARD:
        bll_lifecycle.advance_request(repo, agent, created.id, target)
    with pytest.raises(TransitionNotAllowedError, match="terminée"):
        bll_lifecycle.advance_request(repo, agent, created.id, "remise")


@pytest.mark.parametrize("who", ["student", "responsable"])
def test_only_the_agent_advances(repo, student, responsable, agent, who):
    created = _submit(repo, student)
    actor = student if who == "student" else responsable
    with pytest.raises(ForbiddenError):
        bll_lifecycle.advance_request(repo, actor, created.id, "recue")


def test_unknown_request(repo, agent):
    with pytest.raises(RequestNotFoundError):
        bll_lifecycle.advance_request(repo, agent, 9999, "recue")
    with pytest.raises(RequestNotFoundError):
        bll_lifecycle.get_request_detail(repo, agent, 9999)


def test_unknown_status_is_refused(repo, student, agent):
    created = _submit(repo, student)
    with pytest.raises(InvalidStatusFilterError):
        bll_lifecycle.advance_request(repo, agent, created.id, "termine")
    with pytest.raises(InvalidStatusFilterError):
        bll_lifecycle.list_requests(repo, agent, "termine")


def test_staff_lists_everything_newest_first_and_filters(repo, student, other_student, agent, responsable):
    first = _submit(repo, student)
    second = _submit(repo, other_student)
    bll_lifecycle.advance_request(repo, agent, second.id, "recue")
    for actor in (agent, responsable):
        assert [v.request.id for v in bll_lifecycle.list_requests(repo, actor)] == [second.id, first.id]
    assert [v.request.id for v in bll_lifecycle.list_requests(repo, agent, "recue")] == [second.id]


def test_students_cannot_list_the_queue(repo, student):
    with pytest.raises(ForbiddenError):
        bll_lifecycle.list_requests(repo, student)


def test_my_requests_are_only_mine(repo, student, other_student, agent):
    mine = _submit(repo, student)
    _submit(repo, other_student)
    views = bll_lifecycle.list_my_requests(repo, student)
    assert [v.request.id for v in views] == [mine.id]
    assert views[0].document_type_label == "Attestation"
    with pytest.raises(ForbiddenError):
        bll_lifecycle.list_my_requests(repo, agent)


def test_a_student_cannot_read_another_students_request(repo, student, other_student, responsable):
    theirs = _submit(repo, other_student)
    with pytest.raises(RequestNotFoundError):
        bll_lifecycle.get_request_detail(repo, student, theirs.id)
    assert bll_lifecycle.get_request_detail(repo, other_student, theirs.id).next_status is None
    assert bll_lifecycle.get_request_detail(repo, responsable, theirs.id).next_status is None


class _Repo:
    """Dépôt réduit à la transition concurrente, difficile à produire avec la vraie base."""

    def __init__(self, view):
        self.view = view

    def get_view(self, _):
        return self.view

    def change_status(self, *args, **kwargs):
        return False


def test_concurrent_change_is_refused(repo, student, agent):
    view = bll_lifecycle.get_request_detail(repo, agent, _submit(repo, student).id).view
    with pytest.raises(TransitionNotAllowedError, match="quelqu'un d'autre"):
        bll_lifecycle.advance_request(_Repo(view), agent, view.request.id, "recue")
