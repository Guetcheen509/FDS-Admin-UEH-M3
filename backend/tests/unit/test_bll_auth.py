from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.bll import bll_accounts, bll_auth
from app.core.config import settings
from app.core.exceptions import AccountLockedError, AuthenticationError, InvalidCredentialsError
from app.core.security import create_access_token
from app.dal.dal_users import UserRepository
from app.entities.ent_reference import Role

NOW = datetime(2026, 11, 6, 12, 0, tzinfo=UTC)
PASSWORD = "motdepasse8"


@pytest.fixture
def repo(db_session):
    return UserRepository(db_session)


@pytest.fixture
def student(repo):
    return bll_accounts.register_student(repo, "Joas", "Noël", "joas@exemple.com", "EN-2024-001", PASSWORD)


def _fail(repo, times, now=NOW):
    for _ in range(times):
        with pytest.raises((InvalidCredentialsError, AccountLockedError)):
            bll_auth.authenticate(repo, "joas@exemple.com", "mauvais-mdp", now=now)


def test_login_returns_an_8_hour_token(repo, student):
    session = bll_auth.authenticate(repo, "JOAS@exemple.com", PASSWORD, now=NOW)
    assert session.user.id == student.id
    assert session.expires_at == NOW + timedelta(hours=8)
    payload = jwt.decode(session.access_token, settings.jwt_secret, algorithms=["HS256"], options={"verify_exp": False})
    assert set(payload) == {"sub", "role", "iat", "exp"}
    assert payload["sub"] == str(student.id) and payload["role"] == "etudiant"
    assert payload["exp"] - payload["iat"] == 8 * 3600


@pytest.mark.parametrize(("email", "password"), [("inconnu@exemple.com", PASSWORD), ("joas@exemple.com", "mauvais-mdp")])
def test_unknown_email_and_wrong_password_give_the_same_error(repo, student, email, password):
    with pytest.raises(InvalidCredentialsError) as error:
        bll_auth.authenticate(repo, email, password, now=NOW)
    assert error.value.message == "Adresse e-mail ou mot de passe incorrect."


def test_demo_users_without_password_cannot_log_in(repo):
    with pytest.raises(InvalidCredentialsError):
        bll_auth.authenticate(repo, "etudiant.demo@fds-admin.invalid", "", now=NOW)


def test_fifth_failure_locks_for_15_minutes_even_with_right_password(repo, student):
    _fail(repo, 4)
    with pytest.raises(AccountLockedError) as error:
        bll_auth.authenticate(repo, "joas@exemple.com", "mauvais-mdp", now=NOW)
    assert "Réessayez dans 15 minutes" in error.value.message
    with pytest.raises(AccountLockedError) as error:
        bll_auth.authenticate(repo, "joas@exemple.com", PASSWORD, now=NOW + timedelta(minutes=14, seconds=30))
    assert "Réessayez dans 1 minute." in error.value.message


def test_lock_expires_after_15_minutes(repo, student):
    _fail(repo, 5)
    session = bll_auth.authenticate(repo, "joas@exemple.com", PASSWORD, now=NOW + timedelta(minutes=15, seconds=1))
    assert session.user.id == student.id


def test_after_an_expired_lock_the_counter_restarts(repo, student):
    _fail(repo, 5)
    later = NOW + timedelta(minutes=16)
    _fail(repo, 4, now=later)  # 4 échecs ne rebloquent pas
    assert bll_auth.authenticate(repo, "joas@exemple.com", PASSWORD, now=later).user.id == student.id


def test_success_resets_the_counter(repo, student):
    _fail(repo, 4)
    bll_auth.authenticate(repo, "joas@exemple.com", PASSWORD, now=NOW)
    _fail(repo, 4)  # de nouveau 4 échecs sans blocage
    assert bll_auth.authenticate(repo, "joas@exemple.com", PASSWORD, now=NOW).user.id == student.id


def test_current_user_reads_a_valid_token(repo, student):
    token = bll_auth.authenticate(repo, "joas@exemple.com", PASSWORD).access_token
    assert bll_auth.current_user(repo, token).role is Role.ETUDIANT


@pytest.mark.parametrize(
    "token",
    [
        None,
        "",
        "pas.un.jeton",
        create_access_token(1, "etudiant", datetime.now(UTC), timedelta(hours=8), "autre-cle"),
        create_access_token(1, "etudiant", datetime.now(UTC) - timedelta(hours=9), timedelta(hours=8), settings.jwt_secret),
        create_access_token(999999, "etudiant", datetime.now(UTC), timedelta(hours=8), settings.jwt_secret),
        jwt.encode({"sub": "abc", "iat": 1, "exp": 4102444800}, settings.jwt_secret, algorithm="HS256"),
        jwt.encode({"sub": "1", "exp": 4102444800}, settings.jwt_secret, algorithm="HS256"),
    ],
    ids=["absent", "vide", "illisible", "autre-cle", "expire", "compte-disparu", "sub-non-numerique", "sans-iat"],
)
def test_current_user_refuses_bad_tokens(repo, token):
    with pytest.raises(AuthenticationError):
        bll_auth.current_user(repo, token)
