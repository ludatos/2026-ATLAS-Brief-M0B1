"""Configuration des connexions SQLAlchemy du Data Mart."""

from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker


def create_db_engine(database_url: str | None = None) -> Engine:
    """Construit l'engine depuis une URL explicite ou ``DATABASE_URL``.

    Pour PostgreSQL avec psycopg, le format est
    ``postgresql+psycopg://<user>:<password>@<host>:<port>/<database>``.
    L'utilisateur et le mot de passe sont donc dans l'URL. Fournissez-la via
    ``DATABASE_URL`` plutôt que de l'inscrire dans le code ; encodez en pourcent
    les caractères réservés présents dans l'utilisateur ou le mot de passe.
    """
    if database_url is None:
        database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "Définir DATABASE_URL ou fournir une URL de base de données."
        )

    return create_engine(database_url, pool_pre_ping=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Construit une fabrique de sessions liée à l'engine fourni."""
    return sessionmaker(bind=engine, expire_on_commit=False)
