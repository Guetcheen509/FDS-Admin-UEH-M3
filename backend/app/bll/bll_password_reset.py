"""Mot de passe oublié (US-010) : SOLUTION_DESIGN.md §7, PRD §6 capacité 2.

Le jeton est aléatoire (256 bits) et à usage unique ; seul son condensé SHA-256
est stocké, avec une expiration à 1 heure. La demande répond de la même façon
que le compte existe ou non.
"""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from email_validator import EmailNotValidError, validate_email

from app.bll.bll_accounts import check_password
from app.core.config import settings
from app.core.exceptions import InvalidResetTokenError
from app.core.security import hash_password
from app.dal.dal_users import UserRepository
from app.entities.ent_request import OutgoingEmail

RESET_LIFETIME = timedelta(hours=1)
RESET_PATH = "/reinitialiser-mot-de-passe"


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def reset_email(to: str, first_name: str, link: str) -> OutgoingEmail:
    body = (
        f"Bonjour {first_name},\n\n"
        "Vous avez demandé à changer le mot de passe de votre compte FDS Admin.\n"
        "Pour en choisir un nouveau, ouvrez ce lien (valable 1 heure, une seule fois) :\n\n"
        f"{link}\n\n"
        "Si vous n'êtes pas à l'origine de cette demande, ignorez ce message : votre mot de passe ne change pas.\n\n"
        "Faculté des Sciences — FDS Admin"
    )
    return OutgoingEmail(to=to, subject="FDS Admin — changer votre mot de passe", body=body)


def request_password_reset(repo: UserRepository, email: str, now: datetime | None = None) -> OutgoingEmail | None:
    """Prépare l'e-mail de réinitialisation, ou None si l'adresse n'a pas de compte.

    L'appelant répond toujours de la même façon : il ne doit pas révéler la différence.
    """
    try:
        address = validate_email(email.strip(), check_deliverability=False).normalized.lower()
    except EmailNotValidError:
        return None
    user = repo.get_user_by_email(address)
    if user is None:
        return None
    now = (now or datetime.now(UTC)).astimezone(UTC)
    token = secrets.token_urlsafe(32)
    repo.set_reset_token(user.id, hash_token(token), now + RESET_LIFETIME)
    link = f"{settings.frontend_url.rstrip('/')}{RESET_PATH}?token={token}"
    return reset_email(user.email, user.first_name, link)


def reset_password(repo: UserRepository, token: str, new_password: str, now: datetime | None = None) -> None:
    """Change le mot de passe si le jeton est valable ; le jeton ne sert qu'une fois."""
    now = (now or datetime.now(UTC)).astimezone(UTC)
    found = repo.find_by_reset_token(hash_token(token)) if token else None
    if found is None:
        raise InvalidResetTokenError()
    user, expires_at = found
    if expires_at <= now:
        repo.clear_reset_token(user.id)
        raise InvalidResetTokenError()
    check_password(new_password)
    repo.set_password(user.id, hash_password(new_password))
    repo.clear_reset_token(user.id)
