from datetime import UTC, datetime, timedelta
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.bll import bll_auth, bll_password_reset
from app.core.exceptions import InvalidCredentialsError, InvalidResetTokenError, PasswordTooShortError
from app.dal import dal_email
from app.dal.dal_email import BrevoEmailSender, NullEmailSender, SmtpEmailSender, get_email_sender
from app.dal.dal_users import UserRepository
from app.entities.ent_request import OutgoingEmail
from app.main import app

NOW = datetime(2026, 11, 6, 12, 0, tzinfo=UTC)


@pytest.fixture
def repo(db_session):
    return UserRepository(db_session)


def _token_from(email: OutgoingEmail) -> str:
    link = next(line for line in email.body.splitlines() if "token=" in line)
    return parse_qs(urlparse(link.strip()).query)["token"][0]


# --- BLL ---


def test_request_prepares_an_email_and_stores_only_a_hash(repo, db_session, student):
    email = bll_password_reset.request_password_reset(repo, "ETUDIANT@exemple.com", now=NOW)
    assert email.to == "etudiant@exemple.com"
    assert "Bonjour Étudiant" in email.body and "valable 1 heure" in email.body
    token = _token_from(email)
    assert "http://localhost:5173/reinitialiser-mot-de-passe?token=" in email.body
    stored, expires = db_session.execute(
        text("SELECT reset_token_hash, reset_token_expires_at FROM users WHERE id = :id"), {"id": student.id}
    ).one()
    assert stored == bll_password_reset.hash_token(token) and token not in stored
    assert str(expires).startswith("2026-11-06 13:00")


@pytest.mark.parametrize("email", ["inconnu@exemple.com", "pas-une-adresse", ""])
def test_unknown_or_invalid_addresses_get_no_email(repo, email):
    assert bll_password_reset.request_password_reset(repo, email, now=NOW) is None


def test_reset_changes_the_password_once(repo, student):
    token = _token_from(bll_password_reset.request_password_reset(repo, "etudiant@exemple.com", now=NOW))
    bll_password_reset.reset_password(repo, token, "nouveau-mdp", now=NOW + timedelta(minutes=30))
    assert bll_auth.authenticate(repo, "etudiant@exemple.com", "nouveau-mdp").user.id == student.id
    with pytest.raises(InvalidCredentialsError):
        bll_auth.authenticate(repo, "etudiant@exemple.com", "motdepasse8")
    with pytest.raises(InvalidResetTokenError):  # usage unique
        bll_password_reset.reset_password(repo, token, "encore-un-mdp", now=NOW + timedelta(minutes=31))


def test_expired_token_is_refused_and_cleared(repo, db_session, student):
    token = _token_from(bll_password_reset.request_password_reset(repo, "etudiant@exemple.com", now=NOW))
    with pytest.raises(InvalidResetTokenError):
        bll_password_reset.reset_password(repo, token, "nouveau-mdp", now=NOW + timedelta(hours=1, seconds=1))
    assert db_session.execute(text("SELECT reset_token_hash FROM users WHERE id = :id"), {"id": student.id}).scalar() is None


def test_a_new_request_replaces_the_old_link(repo, student):
    old = _token_from(bll_password_reset.request_password_reset(repo, "etudiant@exemple.com", now=NOW))
    new = _token_from(bll_password_reset.request_password_reset(repo, "etudiant@exemple.com", now=NOW))
    with pytest.raises(InvalidResetTokenError):
        bll_password_reset.reset_password(repo, old, "nouveau-mdp", now=NOW)
    bll_password_reset.reset_password(repo, new, "nouveau-mdp", now=NOW)


@pytest.mark.parametrize("token", ["", "inconnu"])
def test_unknown_tokens_are_refused(repo, token):
    with pytest.raises(InvalidResetTokenError):
        bll_password_reset.reset_password(repo, token, "nouveau-mdp", now=NOW)


def test_short_password_is_refused_and_the_link_stays_valid(repo, student):
    token = _token_from(bll_password_reset.request_password_reset(repo, "etudiant@exemple.com", now=NOW))
    with pytest.raises(PasswordTooShortError):
        bll_password_reset.reset_password(repo, token, "court", now=NOW)
    bll_password_reset.reset_password(repo, token, "nouveau-mdp", now=NOW)


def test_reset_unlocks_the_account(repo, student):
    repo.record_login_failure(student.id, 0, datetime.now(UTC) + timedelta(minutes=15))
    token = _token_from(bll_password_reset.request_password_reset(repo, "etudiant@exemple.com"))
    bll_password_reset.reset_password(repo, token, "nouveau-mdp")
    assert bll_auth.authenticate(repo, "etudiant@exemple.com", "nouveau-mdp").user.id == student.id


# --- Envoi ---


def test_without_configuration_nothing_is_sent(monkeypatch):
    monkeypatch.setattr(dal_email.settings, "smtp_password", None)
    monkeypatch.setattr(dal_email.settings, "brevo_api_key", None)
    assert isinstance(get_email_sender(), NullEmailSender)


def test_brevo_is_preferred_and_uses_smtp_username_as_sender(monkeypatch):
    monkeypatch.setattr(dal_email.settings, "brevo_api_key", "cle-brevo")
    monkeypatch.setattr(dal_email.settings, "email_from", None)
    monkeypatch.setattr(dal_email.settings, "smtp_username", "expediteur@exemple.com")
    monkeypatch.setattr(dal_email.settings, "smtp_password", "x")
    sender = get_email_sender()
    assert isinstance(sender, BrevoEmailSender) and sender._sender == "expediteur@exemple.com"


class _Response:
    status = 201

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_brevo_sender_posts_the_email_over_https():
    seen = {}

    def opener(request, timeout):
        seen["request"], seen["timeout"] = request, timeout
        return _Response()

    BrevoEmailSender("cle-brevo", "expediteur@exemple.com", opener=opener).send(
        OutgoingEmail(to="a@exemple.com", subject="Sujet", body="Corps")
    )
    request = seen["request"]
    import json as _json

    body = _json.loads(request.data)
    assert request.full_url == "https://api.brevo.com/v3/smtp/email" and request.get_method() == "POST"
    assert request.get_header("Api-key") == "cle-brevo"
    assert body == {
        "sender": {"name": "FDS Admin", "email": "expediteur@exemple.com"},
        "to": [{"email": "a@exemple.com"}],
        "subject": "Sujet",
        "textContent": "Corps",
    }


@pytest.mark.parametrize(
    "failure",
    [
        __import__("urllib.error").error.HTTPError("https://api.brevo.com", 401, "Unauthorized", {}, None),
        __import__("urllib.error").error.URLError("réseau"),
        OSError("réseau"),
    ],
)
def test_brevo_failures_never_raise(failure):
    def opener(request, timeout):
        raise failure

    BrevoEmailSender("cle", "expediteur@exemple.com", opener=opener).send(
        OutgoingEmail(to="a@exemple.com", subject="Sujet", body="Corps")
    )


def test_with_smtp_settings_the_smtp_sender_is_used(monkeypatch):
    monkeypatch.setattr(dal_email.settings, "brevo_api_key", None)
    monkeypatch.setattr(dal_email.settings, "smtp_username", "expediteur@exemple.com")
    monkeypatch.setattr(dal_email.settings, "smtp_password", "mot-de-passe-application")
    assert isinstance(get_email_sender(), SmtpEmailSender)


class _FakeSMTP:
    sent: list = []
    fail = False

    def __init__(self, host, port, timeout):
        self.calls = [("connect", host, port)]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def starttls(self):
        pass

    def login(self, user, password):
        if _FakeSMTP.fail:
            raise OSError("réseau")

    def send_message(self, message):
        _FakeSMTP.sent.append(message)


def test_smtp_sender_sends_and_swallows_failures(monkeypatch):
    monkeypatch.setattr(dal_email.smtplib, "SMTP", _FakeSMTP)
    sender = SmtpEmailSender("smtp.exemple.com", 587, "expediteur@exemple.com", "x")
    sender.send(OutgoingEmail(to="a@exemple.com", subject="Sujet", body="Corps"))
    assert _FakeSMTP.sent[-1]["To"] == "a@exemple.com" and "FDS Admin" in _FakeSMTP.sent[-1]["From"]
    _FakeSMTP.fail = True
    sender.send(OutgoingEmail(to="a@exemple.com", subject="Sujet", body="Corps"))  # ne lève rien
    _FakeSMTP.fail = False


def test_null_sender_never_logs_the_body(capsys):
    NullEmailSender().send(OutgoingEmail(to="a@exemple.com", subject="Sujet", body="lien-secret?token=abc"))
    assert "token=abc" not in capsys.readouterr().out


# --- API ---


class _Capture:
    def __init__(self):
        self.sent = []

    def send(self, email):
        self.sent.append(email)


@pytest.fixture
def capture():
    sender = _Capture()
    app.dependency_overrides[get_email_sender] = lambda: sender
    yield sender
    app.dependency_overrides.pop(get_email_sender, None)


def test_api_forgot_then_reset(student, capture):
    client = TestClient(app)
    known = client.post("/api/v1/auth/forgot-password", json={"email": "etudiant@exemple.com"})
    unknown = client.post("/api/v1/auth/forgot-password", json={"email": "inconnu@exemple.com"})
    assert known.status_code == unknown.status_code == 202
    assert known.json() == unknown.json()
    assert len(capture.sent) == 1
    token = _token_from(capture.sent[0])
    done = client.post("/api/v1/auth/reset-password", json={"token": token, "password": "nouveau-mdp"})
    assert done.status_code == 200
    again = client.post("/api/v1/auth/reset-password", json={"token": token, "password": "nouveau-mdp"})
    assert again.status_code == 400
    assert again.json() == {"detail": "Ce lien n'est plus valable. Demandez-en un nouveau."}
    assert client.post("/api/v1/auth/login", json={"email": "etudiant@exemple.com", "password": "nouveau-mdp"}).status_code == 200


def test_api_short_password_is_422(student, capture):
    client = TestClient(app)
    client.post("/api/v1/auth/forgot-password", json={"email": "etudiant@exemple.com"})
    token = _token_from(capture.sent[0])
    response = client.post("/api/v1/auth/reset-password", json={"token": token, "password": "court"})
    assert response.status_code == 422
