"""Envoi des e-mails (ADR-006) : le seul fichier qui parle au serveur SMTP.

Sans mot de passe SMTP configuré (poste local, tests), `NullEmailSender` ne fait
que journaliser qu'un e-mail n'a pas été envoyé — jamais son contenu, qui peut
porter un lien de réinitialisation (AGENTS.md §5).
"""

import smtplib
from email.message import EmailMessage

import structlog

from app.core.config import settings
from app.entities.ent_request import OutgoingEmail

logger = structlog.get_logger(__name__)


class SmtpEmailSender:
    def __init__(self, host: str, port: int, username: str, password: str) -> None:
        self._host, self._port, self._username, self._password = host, port, username, password

    def send(self, email: OutgoingEmail) -> None:
        message = EmailMessage()
        message["From"] = f"FDS Admin <{self._username}>"
        message["To"] = email.to
        message["Subject"] = email.subject
        message.set_content(email.body)
        try:
            with smtplib.SMTP(self._host, self._port, timeout=20) as server:
                server.starttls()
                server.login(self._username, self._password)
                server.send_message(message)
            logger.info("email_sent", subject=email.subject)
        except (smtplib.SMTPException, OSError) as error:
            # Un e-mail perdu ne doit jamais faire échouer la demande de l'utilisateur.
            logger.error("email_failed", subject=email.subject, error=type(error).__name__)


class NullEmailSender:
    def send(self, email: OutgoingEmail) -> None:
        logger.warning("email_not_sent_smtp_not_configured", subject=email.subject)


def get_email_sender():
    if settings.smtp_username and settings.smtp_password:
        return SmtpEmailSender(settings.smtp_host, settings.smtp_port, settings.smtp_username, settings.smtp_password)
    return NullEmailSender()
