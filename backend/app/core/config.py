from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # backend/.env, quel que soit le dossier d'où l'API est lancée.
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[2] / ".env", extra="ignore")

    database_url: str = "postgresql+psycopg://fds:fds@localhost:5432/fds_admin"
    environment: str = "development"
    log_level: str = "INFO"
    # Origines du frontend autorisées à appeler l'API, séparées par des
    # virgules (par exemple l'URL Vercel de production).
    cors_origins: str = "http://localhost:5173"

    # Les secrets n'ont AUCUNE valeur par défaut : une variable manquante fait
    # échouer le démarrage plutôt que de tourner sans sécurité.
    jwt_secret: str
    jwt_lifetime_hours: int = 8

    # E-mails (ADR-006). Sans SMTP_PASSWORD, rien n'est envoyé (poste local, tests).
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    # Envoi par l'API HTTPS de Brevo (ADR-013) : prioritaire sur SMTP, que Render
    # bloque sur son offre gratuite. L'expéditeur est EMAIL_FROM, sinon SMTP_USERNAME.
    brevo_api_key: str | None = None
    email_from: str | None = None
    # Adresse publique du site, pour les liens envoyés par e-mail.
    frontend_url: str = "http://localhost:5173"
    # Jeton partagé avec la tâche quotidienne GitHub Actions (US-017, ADR-007).
    # Sans valeur, la route interne d'expiration est fermée (503).
    cron_token: str | None = None

    @field_validator("database_url")
    @classmethod
    def use_psycopg_driver(cls, value: str) -> str:
        """Neon et Render fournissent une URL `postgresql://` ou `postgres://` ;
        SQLAlchemy y choisirait psycopg2, que nous n'installons pas."""
        for prefix in ("postgresql://", "postgres://"):
            if value.startswith(prefix):
                return "postgresql+psycopg://" + value[len(prefix):]
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


settings = Settings()
