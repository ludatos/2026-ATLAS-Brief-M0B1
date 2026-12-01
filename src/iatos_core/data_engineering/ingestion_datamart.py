"""Ingestion transactionnelle du Parquet crédit vers le Data Mart."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from iatos_core.config import DATA_DIR
from iatos_core.data_engineering.database import create_db_engine
from iatos_core.data_engineering.schema_star import (
    DimClient,
    DimHistoriqueFinancier,
    DimSituationPro,
    FctDemandesCredit,
    init_db,
)

SOURCE_COLUMNS = (
    "id_dossier",
    "montant_demande",
    "duree_mois",
    "revenu_mensuel",
    "taux_endettement",
    "age",
    "sexe",
    "statut_marital",
    "nationalite",
    "situation_logement",
    "anciennete_emploi_mois",
    "type_contrat",
    "epargne_globale",
    "nb_credits_actifs",
    "incident_precedent",
    "score_credit",
    "decision_octroi",
)


def ingest_dataframe(data: pd.DataFrame, engine: Engine) -> int:
    """Charge un lot complet, sans doublons, dans une transaction unique."""
    missing_columns = sorted(set(SOURCE_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError(f"Colonnes manquantes dans le Parquet : {missing_columns}")

    source = data.loc[:, SOURCE_COLUMNS].copy()
    if source["id_dossier"].isna().any():
        raise ValueError("id_dossier ne peut pas être vide.")
    if source["id_dossier"].duplicated().any():
        raise ValueError("Le lot contient des id_dossier en double.")
    if source.isna().any().any():
        missing_values = source.columns[source.isna().any()].tolist()
        raise ValueError(
            "Le lot doit être préparé avant ingestion ; valeurs nulles dans "
            f"{missing_values}."
        )

    numeric_columns = source.select_dtypes(include="number").columns
    numeric_values = source[numeric_columns].to_numpy(dtype=float)
    if not np.isfinite(numeric_values).all():
        raise ValueError("Le lot contient des valeurs numériques non finies.")
    if source.empty:
        return 0

    init_db(engine)
    with Session(engine) as session, session.begin():
        dossier_ids = source["id_dossier"].tolist()
        existing_ids = session.scalars(
            select(FctDemandesCredit.id_dossier).where(
                FctDemandesCredit.id_dossier.in_(dossier_ids)
            )
        ).all()
        if existing_ids:
            preview = sorted(existing_ids)[:5]
            raise ValueError(
                "Ingestion annulée : des dossiers existent déjà dans le Data Mart "
                f"(exemples : {preview})."
            )

        clients = [
            DimClient(
                id_dossier_source=str(row.id_dossier),
                age=int(row.age),
                sexe=str(row.sexe),
                statut_marital=str(row.statut_marital),
                nationalite=str(row.nationalite),
            )
            for row in source.itertuples(index=False)
        ]
        situations = [
            DimSituationPro(
                situation_logement=str(row.situation_logement),
                anciennete_emploi_mois=int(row.anciennete_emploi_mois),
                type_contrat=str(row.type_contrat),
                revenu_mensuel=row.revenu_mensuel,
            )
            for row in source.itertuples(index=False)
        ]
        historiques = [
            DimHistoriqueFinancier(
                epargne_globale=row.epargne_globale,
                nb_credits_actifs=int(row.nb_credits_actifs),
                incident_precedent=str(row.incident_precedent),
            )
            for row in source.itertuples(index=False)
        ]
        session.add_all([*clients, *situations, *historiques])
        session.flush()

        facts = pd.DataFrame(
            {
                "id_dossier": source["id_dossier"].tolist(),
                "date_key": [None] * len(source),
                "client_key": [dimension.client_key for dimension in clients],
                "situation_key": [
                    dimension.situation_key for dimension in situations
                ],
                "historique_key": [
                    dimension.historique_key for dimension in historiques
                ],
                "montant_demande": source["montant_demande"].tolist(),
                "duree_mois": source["duree_mois"].astype(int).tolist(),
                "taux_endettement": source["taux_endettement"].tolist(),
                "score_credit": source["score_credit"].tolist(),
                "decision_octroi": source["decision_octroi"].astype(int).tolist(),
            }
        )
        facts.to_sql(
            FctDemandesCredit.__tablename__,
            con=session.connection(),
            if_exists="append",
            index=False,
            chunksize=500,
            method="multi",
            dtype={
                column.name: column.type
                for column in FctDemandesCredit.__table__.columns
            },
        )

    return len(source)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ingère le Parquet préparé dans le Data Mart crédit."
    )
    parser.add_argument(
        "--parquet",
        type=Path,
        default=DATA_DIR / "credit_risk_clean.parquet",
        help="Chemin du fichier Parquet préparé.",
    )
    args = parser.parse_args()
    if not args.parquet.is_file():
        raise FileNotFoundError(f"Fichier Parquet introuvable : {args.parquet}")

    engine = create_db_engine()
    try:
        frame = pd.read_parquet(args.parquet)
        inserted = ingest_dataframe(frame, engine)
        print(f"{inserted} demandes ingérées depuis {args.parquet}.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
