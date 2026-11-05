from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://fds:fds@localhost:5432/fds_admin"
    environment: str = "development"
    log_level: str = "INFO"
    # Origines du frontend autorisées à appeler l'API, séparées par des
    # virgules (par exemple l'URL Vercel de production).
    cors_origins: str = "http://localhost:5173"

    # Les secrets (clé de signature JWT, clés Supabase, mot de passe SMTP)
    # n'ont AUCUNE valeur par défaut : ils arrivent avec les stories qui en
    # ont besoin, et une variable manquante doit alors faire échouer le
    # démarrage.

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
