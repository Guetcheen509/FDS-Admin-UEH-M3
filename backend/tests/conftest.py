"""Base de test : un fichier SQLite construit par les VRAIES migrations Alembic.

DATABASE_URL est posée avant tout import de app/, pour que le moteur de
app.dal.database pointe dessus (elle prime sur un éventuel .env local).
"""

import os
import tempfile
from pathlib import Path

_DB_FILE = Path(tempfile.mkdtemp(prefix="fds-tests-")) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_DB_FILE.as_posix()}"
os.environ.setdefault("ENVIRONMENT", "test")
os.environ["JWT_SECRET"] = "cle-de-test-uniquement-jamais-en-production"

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402

BACKEND = Path(__file__).resolve().parents[1]


def alembic_config() -> Config:
    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND / "alembic"))
    return config


@pytest.fixture(scope="session", autouse=True)
def migrated_database():
    command.upgrade(alembic_config(), "head")
    yield


@pytest.fixture
def db_session():
    from app.dal.database import SessionLocal

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(autouse=True)
def clean_requests():
    """Chaque test part sans demande ni compte créé ; les données de la migration restent."""
    yield
    from sqlalchemy import text

    from app.dal.database import engine

    with engine.begin() as connection:
        connection.execute(text("DELETE FROM status_history"))
        connection.execute(text("DELETE FROM requests"))
        # Comptes créés par un test ; les utilisateurs émulés (adresses .invalid) restent.
        connection.execute(text("DELETE FROM users WHERE email NOT LIKE '%.invalid'"))
