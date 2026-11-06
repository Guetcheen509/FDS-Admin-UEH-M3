"""La migration monte et descend sur une base vierge, et ses contraintes mordent."""

import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config

from tests.conftest import BACKEND


@pytest.fixture
def fresh_db(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'fresh.db').as_posix()}"
    from app.core.config import settings

    monkeypatch.setattr(settings, "database_url", url)
    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND / "alembic"))
    return config, sa.create_engine(url)


def test_upgrade_then_downgrade(fresh_db):
    config, engine = fresh_db
    command.upgrade(config, "head")
    assert {"users", "document_types", "requests", "status_history", "attachments"} <= set(sa.inspect(engine).get_table_names())
    command.downgrade(config, "base")
    assert "requests" not in sa.inspect(engine).get_table_names()


@pytest.mark.parametrize(
    ("column", "value"),
    [("status", "inconnu"), ("study_year", "MPC-III")],
)
def test_check_constraints_refuse_bad_values(fresh_db, column, value):
    config, engine = fresh_db
    command.upgrade(config, "head")
    values = {"status": "soumise", "study_year": None, column: value}
    with pytest.raises(sa.exc.IntegrityError), engine.begin() as connection:
        connection.execute(
            sa.text(
                "INSERT INTO requests (ticket, student_id, document_type_id, status, study_year, submitted_at,"
                " expected_expiry_at) VALUES ('T', 1, 1, :status, :study_year, '2026-11-05', '2026-11-13')"
            ),
            values,
        )


def test_0004_removes_only_the_demo_users_and_their_data(fresh_db):
    config, engine = fresh_db
    command.upgrade(config, "0003")
    with engine.begin() as c:
        demo_student = c.execute(sa.text("SELECT id FROM users WHERE student_number = '999'")).scalar()
        demo_agent = c.execute(sa.text("SELECT id FROM users WHERE email = 'agent.demo@fds-admin.invalid'")).scalar()
        c.execute(sa.text(
            "INSERT INTO users (first_name, last_name, email, role, created_at, failed_login_count) "
            "VALUES ('Vrai', 'Compte', 'vrai@exemple.com', 'etudiant', '2026-11-06', 0)"
        ))
        c.execute(sa.text(
            "INSERT INTO requests (ticket, student_id, document_type_id, status, submitted_at, expected_expiry_at) "
            "VALUES ('FDS-ET-20261105-001', :s, 2, 'recue', '2026-11-05', '2026-11-13')"
        ), {"s": demo_student})
        request_id = c.execute(sa.text("SELECT id FROM requests")).scalar()
        c.execute(sa.text(
            "INSERT INTO status_history (request_id, old_status, new_status, changed_at, author_id) "
            "VALUES (:r, 'soumise', 'recue', '2026-11-05', :a)"
        ), {"r": request_id, "a": demo_agent})
    command.upgrade(config, "head")
    with engine.connect() as c:
        assert c.execute(sa.text("SELECT email FROM users")).scalars().all() == ["vrai@exemple.com"]
        assert c.execute(sa.text("SELECT count(*) FROM requests")).scalar() == 0
        assert c.execute(sa.text("SELECT count(*) FROM status_history")).scalar() == 0
    command.downgrade(config, "0003")
    with engine.connect() as c:
        assert c.execute(sa.text("SELECT count(*) FROM users")).scalar() == 3
