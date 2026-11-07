"""Accès de la tâche planifiée (US-017) : un jeton partagé, comparé en temps constant."""

import hmac

from app.core.exceptions import CronNotConfiguredError, CronTokenInvalidError


def check_cron_token(given: str | None, expected: str | None) -> None:
    if not expected:
        raise CronNotConfiguredError()
    if not given or not hmac.compare_digest(given.encode(), expected.encode()):
        raise CronTokenInvalidError()
