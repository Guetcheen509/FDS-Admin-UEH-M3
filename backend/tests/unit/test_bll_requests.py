from datetime import UTC, datetime

import pytest
from sqlalchemy import text

from app.bll import bll_requests
from app.core.exceptions import (
    DocumentTypeNotFoundError,
    DuplicateKeyError,
    ForbiddenError,
    InvalidStudyYearError,
    StudyYearNotAllowedError,
    StudyYearRequiredError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import STUDY_YEARS, RequestStatus, Role
from app.entities.ent_request import DocumentType, User
from tests.conftest import card_upload

RELEVE, ATTESTATION = 1, 2  # identifiants posés par la migration 0001
NOON_UTC = datetime(2026, 11, 5, 17, 0, tzinfo=UTC)  # 12 h en Haïti


@pytest.mark.parametrize(
    ("first_name", "expected"),
    [("Joas", "JO"), ("Étudiant", "ET"), ("élodie", "EL"), ("J", "JX"), ("", "XX"), ("J-P", "JP")],
)
def test_ticket_prefix(first_name, expected):
    assert bll_requests.ticket_prefix(first_name) == expected


def test_ticket_day_uses_haiti_date():
    # 02 h UTC le 6 novembre = 21 h le 5 novembre en Haïti.
    assert bll_requests.ticket_day(datetime(2026, 11, 6, 2, 0, tzinfo=UTC)) == "20261105"
    assert bll_requests.ticket_day(NOON_UTC) == "20261105"


def test_format_ticket():
    assert bll_requests.format_ticket("Joas", "20261105", 1) == "FDS-JO-20261105-001"


def _type(requires: bool) -> DocumentType:
    return DocumentType(id=1, label="X", delay_days=8, requires_study_year=requires, active=True)


def test_study_year_required_for_transcript():
    with pytest.raises(StudyYearRequiredError):
        bll_requests.check_study_year(_type(True), None)


def test_study_year_must_be_in_list():
    with pytest.raises(InvalidStudyYearError):
        bll_requests.check_study_year(_type(True), "MPC-III")


def test_study_year_refused_when_not_needed():
    with pytest.raises(StudyYearNotAllowedError):
        bll_requests.check_study_year(_type(False), "MPC-I")


def test_study_year_accepted():
    bll_requests.check_study_year(_type(True), "MPC-II")
    bll_requests.check_study_year(_type(False), None)


def test_study_years_list():
    assert bll_requests.list_study_years() == list(STUDY_YEARS)
    assert len(STUDY_YEARS) == 20


def test_document_types_seeded(db_session):
    labels = [t.label for t in bll_requests.list_document_types(RequestRepository(db_session))]
    assert labels == ["Relevé de notes", "Attestation", "Certificat MPC-II"]


def test_submit_belongs_to_the_connected_student(db_session, student):
    repo = RequestRepository(db_session)
    created = bll_requests.submit_request(repo, student, RELEVE, "MPC-II", now=NOON_UTC, card=card_upload())
    assert created.student_id == student.id
    assert created.ticket == "FDS-ET-20261105-001"
    assert created.status is RequestStatus.SOUMISE
    assert created.study_year == "MPC-II"
    assert created.submitted_at == NOON_UTC
    assert (created.expected_expiry_at - created.submitted_at).days == 8


def test_ticket_uses_the_student_first_name(db_session, other_student):
    created = bll_requests.submit_request(RequestRepository(db_session), other_student, ATTESTATION, None, now=NOON_UTC, card=card_upload())
    assert created.ticket == "FDS-PA-20261105-001"


@pytest.mark.parametrize("role", ["agent", "responsable"])
def test_only_students_submit(db_session, agent, responsable, role):
    actor = agent if role == "agent" else responsable
    with pytest.raises(ForbiddenError):
        bll_requests.submit_request(RequestRepository(db_session), actor, ATTESTATION, None, card=card_upload())


def test_submit_writes_first_history_line(db_session, student):
    created = bll_requests.submit_request(RequestRepository(db_session), student, ATTESTATION, None, now=NOON_UTC, card=card_upload())
    rows = db_session.execute(
        text("SELECT old_status, new_status, author_id FROM status_history WHERE request_id = :id"),
        {"id": created.id},
    ).all()
    assert len(rows) == 1
    assert rows[0][0] is None and rows[0][1] == "soumise" and rows[0][2] == student.id


def test_sequence_counts_requests_of_the_day_and_restarts(db_session, student, other_student):
    repo = RequestRepository(db_session)
    first = bll_requests.submit_request(repo, student, ATTESTATION, None, now=NOON_UTC, card=card_upload())
    second = bll_requests.submit_request(repo, other_student, ATTESTATION, None, now=NOON_UTC, card=card_upload())
    next_day = bll_requests.submit_request(repo, student, ATTESTATION, None, now=datetime(2026, 11, 6, 17, tzinfo=UTC), card=card_upload())
    assert [first.ticket, second.ticket, next_day.ticket] == [
        "FDS-ET-20261105-001",
        "FDS-PA-20261105-002",
        "FDS-ET-20261106-001",
    ]


def test_submit_unknown_type(db_session, student):
    with pytest.raises(DocumentTypeNotFoundError):
        bll_requests.submit_request(RequestRepository(db_session), student, 999, None, card=card_upload())


JOAS = User(id=1, first_name="Joas", last_name="N", role=Role.ETUDIANT)


class _FakeRepo:
    """Dépôt minimal pour les cas que la vraie base ne produit pas facilement."""

    def __init__(self, active=True, collisions=0):
        self.type = DocumentType(id=1, label="A", delay_days=8, requires_study_year=False, active=active)
        self.collisions = collisions
        self.calls = 0

    def get_document_type(self, _):
        return self.type

    def count_tickets_of_day(self, _):
        return self.calls

    def add(self, new, author_id, attachments=()):
        self.calls += 1
        if self.calls <= self.collisions:
            raise DuplicateKeyError(new.ticket)
        return new


def test_inactive_type_is_refused():
    with pytest.raises(DocumentTypeNotFoundError):
        bll_requests.submit_request(_FakeRepo(active=False), JOAS, 1, None, card=card_upload())


def test_ticket_collision_is_retried():
    created = bll_requests.submit_request(_FakeRepo(collisions=1), JOAS, 1, None, now=NOON_UTC, card=card_upload())
    assert created.ticket == "FDS-JO-20261105-002"


def test_ticket_collision_gives_up_after_three_attempts():
    with pytest.raises(DuplicateKeyError):
        bll_requests.submit_request(_FakeRepo(collisions=3), JOAS, 1, None, now=NOON_UTC, card=card_upload())
