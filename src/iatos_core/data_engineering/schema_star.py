"""Schéma en étoile SQLAlchemy pour le Data Mart de scoring crédit."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, SmallInteger, String
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base déclarative des entités du Data Mart."""


class DimClient(Base):
    __tablename__ = "dim_client"

    client_key: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    id_dossier_source: Mapped[str] = mapped_column(String(32), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    sexe: Mapped[str] = mapped_column(String(50), nullable=False)
    statut_marital: Mapped[str] = mapped_column(String(50), nullable=False)
    nationalite: Mapped[str] = mapped_column(String(100), nullable=False)

    demandes: Mapped[list[FctDemandesCredit]] = relationship(
        back_populates="client"
    )


class DimSituationPro(Base):
    __tablename__ = "dim_situation_pro"

    situation_key: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    situation_logement: Mapped[str] = mapped_column(String(100), nullable=False)
    anciennete_emploi_mois: Mapped[int] = mapped_column(Integer, nullable=False)
    type_contrat: Mapped[str] = mapped_column(String(100), nullable=False)
    revenu_mensuel: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    demandes: Mapped[list[FctDemandesCredit]] = relationship(
        back_populates="situation"
    )


class DimHistoriqueFinancier(Base):
    __tablename__ = "dim_historique_financier"

    historique_key: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    epargne_globale: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    nb_credits_actifs: Mapped[int] = mapped_column(Integer, nullable=False)
    incident_precedent: Mapped[str] = mapped_column(String(50), nullable=False)

    demandes: Mapped[list[FctDemandesCredit]] = relationship(
        back_populates="historique"
    )


class FctDemandesCredit(Base):
    __tablename__ = "fct_demandes_credit"

    id_dossier: Mapped[str] = mapped_column(String(32), primary_key=True)
    date_key: Mapped[int | None] = mapped_column(Integer, nullable=True)
    client_key: Mapped[int] = mapped_column(
        ForeignKey("dim_client.client_key"), nullable=False
    )
    situation_key: Mapped[int] = mapped_column(
        ForeignKey("dim_situation_pro.situation_key"), nullable=False
    )
    historique_key: Mapped[int] = mapped_column(
        ForeignKey("dim_historique_financier.historique_key"), nullable=False
    )
    montant_demande: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    duree_mois: Mapped[int] = mapped_column(Integer, nullable=False)
    taux_endettement: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    score_credit: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    decision_octroi: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    client: Mapped[DimClient] = relationship(back_populates="demandes")
    situation: Mapped[DimSituationPro] = relationship(back_populates="demandes")
    historique: Mapped[DimHistoriqueFinancier] = relationship(
        back_populates="demandes"
    )


def init_db(engine: Engine) -> None:
    """Crée les tables du Data Mart dans la base associée à ``engine``."""
    Base.metadata.create_all(engine)
