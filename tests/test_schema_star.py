from sqlalchemy import create_engine, inspect

from iatos_core.data_engineering.schema_star import init_db


def test_init_db_creates_star_schema_and_dimension_foreign_keys() -> None:
    engine = create_engine("sqlite:///:memory:")

    init_db(engine)

    inspector = inspect(engine)
    assert set(inspector.get_table_names()) == {
        "dim_client",
        "dim_historique_financier",
        "dim_situation_pro",
        "fct_demandes_credit",
    }

    foreign_keys = inspector.get_foreign_keys("fct_demandes_credit")
    assert {
        (foreign_key["constrained_columns"][0], foreign_key["referred_table"])
        for foreign_key in foreign_keys
    } == {
        ("client_key", "dim_client"),
        ("situation_key", "dim_situation_pro"),
        ("historique_key", "dim_historique_financier"),
    }

    engine.dispose()
