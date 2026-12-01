import pytest
from sqlalchemy import text

from iatos_core.data_engineering.database import (
    create_db_engine,
    create_session_factory,
)


def test_engine_and_session_factory_can_execute_a_query() -> None:
    engine = create_db_engine("sqlite:///:memory:")
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            assert session.scalar(text("SELECT 1")) == 1
    finally:
        engine.dispose()


def test_engine_uses_database_url_environment_variable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")

    engine = create_db_engine()
    try:
        assert engine.dialect.name == "sqlite"
    finally:
        engine.dispose()


def test_engine_supports_postgresql_psycopg_url() -> None:
    engine = create_db_engine("postgresql+psycopg://localhost/credit")
    try:
        assert engine.dialect.name == "postgresql"
        assert engine.dialect.driver == "psycopg"
    finally:
        engine.dispose()


def test_engine_requires_a_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        create_db_engine()
