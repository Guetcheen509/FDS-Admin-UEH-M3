"""Connexion et session (WS-01, US-007) : SOLUTION_DESIGN.md §7, ADR-009 ; NFR § Sécurité."""

import math
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.exceptions import AccountLockedError, AuthenticationError, InvalidCredentialsError
from app.core.security import create_access_token, read_access_token, verify_password
from app.dal.dal_users import UserRepository
from app.entities.ent_request import User

MAX_FAILED_LOGINS = 5
LOCK_DURATION = timedelta(minutes=15)


@dataclass(frozen=True)
class Session:
    user: User
    access_token: str
    expires_at: datetime


def _minutes_left(locked_until: datetime, now: datetime) -> int:
    return max(1, math.ceil((locked_until - now).total_seconds() / 60))


def authenticate(repo: UserRepository, email: str, password: str, now: datetime | None = None) -> Session:
    """Vérifie les identifiants ; au 5e échec consécutif, bloque le compte 15 minutes.

    E-mail inconnu, mauvais mot de passe et compte sans mot de passe donnent la
    même erreur, pour ne pas révéler quels comptes existent.
    """
    now = (now or datetime.now(UTC)).astimezone(UTC)
    credentials = repo.get_credentials(email.strip())
    if credentials is None:
        raise InvalidCredentialsError()
    user_id = credentials.user.id

    if credentials.locked_until and credentials.locked_until > now:
        raise AccountLockedError(_minutes_left(credentials.locked_until, now))

    if not verify_password(password, credentials.password_hash):
        # Un blocage échu repart d'un compteur à zéro.
        previous = 0 if credentials.locked_until else credentials.failed_login_count
        failures = previous + 1
        if failures >= MAX_FAILED_LOGINS:
            repo.record_login_failure(user_id, 0, now + LOCK_DURATION)
            raise AccountLockedError(_minutes_left(now + LOCK_DURATION, now))
        repo.record_login_failure(user_id, failures, None)
        raise InvalidCredentialsError()

    repo.reset_login_failures(user_id)
    lifetime = timedelta(hours=settings.jwt_lifetime_hours)
    token = create_access_token(user_id, credentials.user.role.value, now, lifetime, settings.jwt_secret)
    return Session(user=credentials.user, access_token=token, expires_at=now + lifetime)


def current_user(repo: UserRepository, token: str | None) -> User:
    """Le compte du porteur d'un jeton valide ; AuthenticationError sinon (401)."""
    if not token:
        raise AuthenticationError()
    payload = read_access_token(token, settings.jwt_secret)
    if payload is None:
        raise AuthenticationError()
    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError) as error:
        raise AuthenticationError() from error
    user = repo.get_user(user_id)
    if user is None:
        raise AuthenticationError()
    return user
