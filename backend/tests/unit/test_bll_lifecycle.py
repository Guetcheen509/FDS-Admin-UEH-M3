from datetime import UTC, datetime

import pytest

from app.bll import bll_lifecycle, bll_requests
from app.core.exceptions import (
    DemoAgentMissingError,
    DemoStudentMissingError,
    InvalidStatusFilterError,
    RequestNotFoundError,
    TransitionNotAllowedError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus, Role

S = RequestStatus
NOON_UTC = datetime(2026, 11, 5, 17, 0, tzinfo=UTC)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


def _submit(repo, document_type_id=2, study_year=None):
    return bll_requests.submit_request(repo, document_type_id, study_year, now=NOON_UTC)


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


def test_full_forward_chain_with_history(repo):
    created = _submit(repo)
    for target in ("recue", "en_traitement", "prete", "remise"):
        detail = bll_lifecycle.advance_request(repo, created.id, target, now=NOON_UTC)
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
    assert history[0].author_role is Role.ETUDIANT
    assert all(h.author_role is Role.AGENT for h in history[1:])


@pytest.mark.parametrize("target", ["en_traitement", "prete", "remise", "soumise", "rejetee"])
def test_skipping_or_going_back_is_refused(repo, target):
    created = _submit(repo)
    with pytest.raises(TransitionNotAllowedError):
        bll_lifecycle.advance_request(repo, created.id, target)
    assert bll_lifecycle.get_request_detail(repo, created.id).view.request.status is S.SOUMISE


def test_finished_request_cannot_change(repo):
    created = _submit(repo)
    for target in ("recue", "en_traitement", "prete", "remise"):
        bll_lifecycle.advance_request(repo, created.id, target)
    with pytest.raises(TransitionNotAllowedError, match="terminée"):
        bll_lifecycle.advance_request(repo, created.id, "remise")


def test_unknown_request(repo):
    with pytest.raises(RequestNotFoundError):
        bll_lifecycle.advance_request(repo, 9999, "recue")
    with pytest.raises(RequestNotFoundError):
        bll_lifecycle.get_request_detail(repo, 9999)


def test_unknown_status_is_refused(repo):
    created = _submit(repo)
    with pytest.raises(InvalidStatusFilterError):
        bll_lifecycle.advance_request(repo, created.id, "termine")
    with pytest.raises(InvalidStatusFilterError):
        bll_lifecycle.list_requests(repo, "termine")


def test_lists_newest_first_and_filter(repo):
    first = _submit(repo)
    second = _submit(repo)
    bll_lifecycle.advance_request(repo, second.id, "recue")
    assert [v.request.id for v in bll_lifecycle.list_requests(repo)] == [second.id, first.id]
    assert [v.request.id for v in bll_lifecycle.list_requests(repo, "recue")] == [second.id]
    mine = bll_lifecycle.list_my_requests(repo)
    assert {v.request.id for v in mine} == {first.id, second.id}
    assert mine[0].document_type_label == "Attestation"
    assert mine[0].student_first_name == "Étudiant"


class _Repo:
    """Dépôt réduit aux cas difficiles à produire avec la vraie base."""

    def __init__(self, view, agent=True, applied=True):
        from app.entities.ent_request import User

        self.view = view
        self.agent = User(id=2, first_name="Agent", last_name="Démo", role=Role.AGENT) if agent else None
        self.applied = applied

    def get_view(self, _):
        return self.view

    def get_demo_agent(self):
        return self.agent

    def get_demo_student(self):
        return None

    def change_status(self, *args, **kwargs):
        return self.applied

    def history(self, _):
        return []


def test_concurrent_change_is_refused(repo):
    view = bll_lifecycle.get_request_detail(repo, _submit(repo).id).view
    with pytest.raises(TransitionNotAllowedError, match="quelqu'un d'autre"):
        bll_lifecycle.advance_request(_Repo(view, applied=False), view.request.id, "recue")


def test_missing_demo_agent(repo):
    view = bll_lifecycle.get_request_detail(repo, _submit(repo).id).view
    with pytest.raises(DemoAgentMissingError):
        bll_lifecycle.advance_request(_Repo(view, agent=False), view.request.id, "recue")


def test_missing_demo_student():
    with pytest.raises(DemoStudentMissingError):
        bll_lifecycle.list_my_requests(_Repo(None))
