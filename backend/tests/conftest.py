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
        connection.execute(text("DELETE FROM ratings"))
        connection.execute(text("DELETE FROM messages"))
        connection.execute(text("DELETE FROM attachments"))
        connection.execute(text("DELETE FROM status_history"))
        connection.execute(text("DELETE FROM requests"))
        # Tous les comptes : depuis US-009, la migration n'en crée plus aucun.
        connection.execute(text("DELETE FROM users"))
        # Types de documents (US-016) : on retire ceux d'un test et on remet ceux de la migration.
        connection.execute(text("DELETE FROM document_types WHERE id > 3"))
        connection.execute(
            text(
                "UPDATE document_types SET delay_days = 8, active = :yes, requires_study_year = (id = 1), "
                "label = CASE id WHEN 1 THEN 'Relevé de notes' WHEN 2 THEN 'Attestation' "
                "ELSE 'Certificat MPC-II' END"
            ),
            {"yes": True},
        )


# --- Comptes réels pour les tests (US-009 : plus d'utilisateurs émulés) ---


def make_user(role: str, email: str, first_name: str = "Joas", student_number: str | None = None):
    """Crée un compte avec le mot de passe « motdepasse8 » et le renvoie (entity User)."""
    from app.core.security import hash_password
    from app.dal.dal_users import UserRepository
    from app.dal.database import SessionLocal
    from app.entities.ent_reference import Role
    from app.entities.ent_request import NewUser

    session = SessionLocal()
    try:
        repo = UserRepository(session)
        user = repo.add_user(NewUser(first_name=first_name, last_name="Test", email=email, role=Role(role), password_hash=hash_password("motdepasse8")))
        if student_number:
            from sqlalchemy import text

            session.execute(text("UPDATE users SET student_number = :n WHERE id = :id"), {"n": student_number, "id": user.id})
            session.commit()
        return user
    finally:
        session.close()


def auth_headers(user) -> dict[str, str]:
    from datetime import UTC, datetime, timedelta

    from app.core.config import settings
    from app.core.security import create_access_token

    token = create_access_token(user.id, user.role.value, datetime.now(UTC), timedelta(hours=8), settings.jwt_secret)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def student():
    return make_user("etudiant", "etudiant@exemple.com", "Étudiant", "EN-2024-001")


@pytest.fixture
def other_student():
    return make_user("etudiant", "autre@exemple.com", "Paul", "EN-2024-002")


@pytest.fixture
def agent():
    return make_user("agent", "agent@exemple.com", "Marie")


@pytest.fixture
def responsable():
    return make_user("responsable", "responsable@exemple.com", "Rose")


# --- Fichiers de test (US-011) ---

PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 32


def card_upload():
    from app.entities.ent_request import Upload

    return Upload(filename="carte.pdf", content=PDF)


def card_files(extra: list[tuple[str, bytes]] | None = None) -> list:
    """`files=` pour un envoi multipart : la carte, puis d'éventuelles pièces."""
    files = [("card", ("carte.pdf", PDF, "application/pdf"))]
    for name, content in extra or []:
        files.append(("attachments", (name, content, "application/octet-stream")))
    return files
