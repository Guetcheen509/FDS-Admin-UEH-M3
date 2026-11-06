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
    assert {"users", "document_types", "requests", "status_history"} <= set(sa.inspect(engine).get_table_names())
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
