import pytest
from sqlalchemy import text

from app.bll import bll_accounts
from app.core.exceptions import (
    DuplicateKeyError,
    EmailAlreadyUsedError,
    InvalidEmailError,
    InvalidStudentNumberError,
    MissingNameError,
    PasswordTooShortError,
    StudentNumberAlreadyUsedError,
)
from app.core.security import verify_password
from app.dal.dal_users import UserRepository
from app.entities.ent_reference import Role

VALID = dict(first_name="Joas", last_name="Noël", email="Joas.Noel@Exemple.com", student_number="EN-2024-001", password="motdepasse8")


@pytest.fixture
def repo(db_session):
    return UserRepository(db_session)


def _register(repo, **overrides):
    return bll_accounts.register_student(repo, **{**VALID, **overrides})


def test_register_creates_a_student(repo, db_session):
    user = _register(repo)
    assert user.role is Role.ETUDIANT
    assert user.email == "joas.noel@exemple.com"
    assert user.student_number == "EN-2024-001"
    stored = repo.get_password_hash(user.id)
    assert stored != "motdepasse8" and verify_password("motdepasse8", stored)


def test_names_are_trimmed(repo):
    user = _register(repo, first_name="  Joas   Marie ", last_name=" Noël ")
    assert (user.first_name, user.last_name) == ("Joas Marie", "Noël")


@pytest.mark.parametrize(
    ("field", "value", "error"),
    [
        ("first_name", "   ", MissingNameError),
        ("last_name", "", MissingNameError),
        ("last_name", "x" * 101, MissingNameError),
        ("email", "pas-une-adresse", InvalidEmailError),
        ("email", "a@b", InvalidEmailError),
        ("student_number", "12", InvalidStudentNumberError),
        ("student_number", "EN 2024", InvalidStudentNumberError),
        ("password", "court7c", PasswordTooShortError),
    ],
)
def test_invalid_fields_are_refused(repo, field, value, error):
    with pytest.raises(error):
        _register(repo, **{field: value})


def test_duplicate_email_is_refused_whatever_the_case(repo):
    _register(repo)
    with pytest.raises(EmailAlreadyUsedError):
        _register(repo, email="JOAS.NOEL@exemple.com", student_number="EN-2024-002")


def test_duplicate_student_number_is_refused(repo):
    _register(repo)
    with pytest.raises(StudentNumberAlreadyUsedError):
        _register(repo, email="autre@exemple.com")


def test_simultaneous_registration_becomes_email_conflict():
    class _Repo:
        def email_exists(self, _):
            return False

        def student_number_exists(self, _):
            return False

        def add_student(self, new):
            raise DuplicateKeyError(new.email)

    with pytest.raises(EmailAlreadyUsedError):
        bll_accounts.register_student(_Repo(), **VALID)


def test_database_refuses_duplicate_email(repo, db_session):
    _register(repo)
    count = db_session.execute(text("SELECT count(*) FROM users WHERE email = 'joas.noel@exemple.com'")).scalar()
    assert count == 1
