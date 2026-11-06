"""Envoi des e-mails : le seul fichier qui parle à un service d'envoi.

Trois façons d'envoyer, choisies par `get_email_sender` selon la configuration :
- **Brevo** (ADR-013), par HTTPS : la voie de production. Render bloque les ports
  SMTP sur son offre gratuite (`reviews/02-epic-002-comptes-review.md` F1) ;
- **SMTP** (ADR-006), gardé comme repli hors de Render ;
- **aucun envoi** sans configuration (poste local, tests).

Dans tous les cas, le contenu d'un e-mail — qui peut porter un lien de
réinitialisation — n'est jamais journalisé (AGENTS.md §5).
"""

import json
import smtplib
import urllib.error
import urllib.request
from email.message import EmailMessage

import structlog

from app.core.config import settings
from app.entities.ent_request import OutgoingEmail

logger = structlog.get_logger(__name__)

SENDER_NAME = "FDS Admin"
BREVO_URL = "https://api.brevo.com/v3/smtp/email"


class BrevoEmailSender:
    """API transactionnelle de Brevo, en HTTPS (port 443, jamais bloqué)."""

    def __init__(self, api_key: str, sender: str, opener=urllib.request.urlopen) -> None:
        self._api_key, self._sender, self._open = api_key, sender, opener

    def send(self, email: OutgoingEmail) -> None:
        payload = {
            "sender": {"name": SENDER_NAME, "email": self._sender},
            "to": [{"email": email.to}],
            "subject": email.subject,
            "textContent": email.body,
        }
        request = urllib.request.Request(
            BREVO_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"api-key": self._api_key, "Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        try:
            with self._open(request, timeout=20) as response:
                logger.info("email_sent", subject=email.subject, provider="brevo", status=response.status)
        except urllib.error.HTTPError as error:
            # 401 : clé refusée ; 400 : expéditeur non vérifié dans Brevo, par exemple.
            logger.error("email_failed", subject=email.subject, provider="brevo", status=error.code)
        except (urllib.error.URLError, OSError) as error:
            logger.error("email_failed", subject=email.subject, provider="brevo", error=type(error).__name__)


class SmtpEmailSender:
    def __init__(self, host: str, port: int, username: str, password: str) -> None:
        self._host, self._port, self._username, self._password = host, port, username, password

    def send(self, email: OutgoingEmail) -> None:
        message = EmailMessage()
        message["From"] = f"{SENDER_NAME} <{self._username}>"
        message["To"] = email.to
        message["Subject"] = email.subject
        message.set_content(email.body)
        try:
            with smtplib.SMTP(self._host, self._port, timeout=20) as server:
                server.starttls()
                server.login(self._username, self._password)
                server.send_message(message)
            logger.info("email_sent", subject=email.subject, provider="smtp")
        except (smtplib.SMTPException, OSError) as error:
            # Un e-mail perdu ne doit jamais faire échouer la demande de l'utilisateur.
            logger.error("email_failed", subject=email.subject, provider="smtp", error=type(error).__name__)


class NullEmailSender:
    def send(self, email: OutgoingEmail) -> None:
        logger.warning("email_not_sent_not_configured", subject=email.subject)


def get_email_sender():
    sender_address = settings.email_from or settings.smtp_username
    if settings.brevo_api_key and sender_address:
        return BrevoEmailSender(settings.brevo_api_key, sender_address)
    if settings.smtp_username and settings.smtp_password:
        return SmtpEmailSender(settings.smtp_host, settings.smtp_port, settings.smtp_username, settings.smtp_password)
    return NullEmailSender()
