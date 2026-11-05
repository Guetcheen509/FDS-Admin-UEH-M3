import pytest

from app.core.config import Settings


@pytest.mark.parametrize(
    "given",
    ["postgresql://u:p@h/db", "postgres://u:p@h/db", "postgresql+psycopg://u:p@h/db"],
)
def test_database_url_uses_psycopg_driver(given):
    assert Settings(database_url=given).database_url == "postgresql+psycopg://u:p@h/db"


def test_sqlite_url_is_left_untouched():
    assert Settings(database_url="sqlite:///x.db").database_url == "sqlite:///x.db"


def test_cors_origins_are_split_and_trimmed():
    settings = Settings(cors_origins=" https://a.app , ,https://b.app")
    assert settings.cors_origin_list == ["https://a.app", "https://b.app"]


@pytest.mark.parametrize(("environment", "expected"), [("production", True), ("development", False)])
def test_is_production(environment, expected):
    assert Settings(environment=environment).is_production is expected
