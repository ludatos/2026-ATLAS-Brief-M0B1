import pandas as pd
import pytest
from sqlalchemy import Integer, create_engine, event, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.dml import Insert

from iatos_core.data_engineering.ingestion_datamart import (
    SOURCE_COLUMNS,
    ingest_dataframe,
)
from iatos_core.data_engineering.schema_star import (
    DimClient,
    DimHistoriqueFinancier,
    DimSituationPro,
    FctDemandesCredit,
)


def _sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            [
                "DOS-1", 10000.0, 36, 2500.0, 0.35, 30, "F", "celibataire",
                "FR", "locataire", 48, "CDI", 1200.0, 1, "aucun", 650.0, 1,
            ],
            [
                "DOS-2", 5000.0, 24, 1800.0, 0.20, 42, "M", "marie", "UE",
                "proprietaire", 120, "CDD", 3000.0, 2, "retard_leger", 580.0, 0,
            ],
        ],
        columns=SOURCE_COLUMNS,
    )


def test_ingestion_populates_dimensions_and_facts_atomically() -> None:
    engine = create_engine("sqlite:///:memory:")
    frame = _sample_frame()

    assert ingest_dataframe(frame, engine) == 2

    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(DimClient)) == 2
        assert session.scalar(select(func.count()).select_from(DimSituationPro)) == 2
        assert (
            session.scalar(select(func.count()).select_from(DimHistoriqueFinancier))
            == 2
        )
        facts = session.scalars(select(FctDemandesCredit)).all()
        assert {fact.id_dossier for fact in facts} == {"DOS-1", "DOS-2"}
        assert all(
            fact.client_key and fact.situation_key and fact.historique_key
            for fact in facts
        )

    engine.dispose()


def test_ingestion_rejects_replayed_ids_without_adding_dimension_rows() -> None:
    engine = create_engine("sqlite:///:memory:")
    frame = _sample_frame()
    ingest_dataframe(frame, engine)

    with pytest.raises(ValueError, match="existent déjà"):
        ingest_dataframe(frame, engine)

    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(DimClient)) == 2
        assert session.scalar(select(func.count()).select_from(FctDemandesCredit)) == 2

    engine.dispose()


def test_ingestion_rejects_nulls_before_writing() -> None:
    engine = create_engine("sqlite:///:memory:")
    frame = _sample_frame()
    frame.loc[0, "type_contrat"] = None

    with pytest.raises(ValueError, match="valeurs nulles"):
        ingest_dataframe(frame, engine)

    engine.dispose()


def test_ingestion_binds_missing_date_keys_as_sql_integers() -> None:
    engine = create_engine("sqlite:///:memory:")
    insert_types = []

    @event.listens_for(engine, "before_execute")
    def capture_fact_insert(connection, statement, multiparams, params, options):
        if (
            isinstance(statement, Insert)
            and statement.table.name == FctDemandesCredit.__tablename__
        ):
            insert_types.append(statement.table.c.date_key.type)

    ingest_dataframe(_sample_frame(), engine)

    assert insert_types
    assert all(isinstance(sql_type, Integer) for sql_type in insert_types)
    with Session(engine) as session:
        assert all(
            fact.date_key is None
            for fact in session.scalars(select(FctDemandesCredit))
        )
    engine.dispose()
