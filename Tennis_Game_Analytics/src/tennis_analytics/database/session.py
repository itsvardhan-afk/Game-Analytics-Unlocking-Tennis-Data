"""Database connection and table initialization."""

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from tennis_analytics.config import DATABASE_URL, PROJECT_ROOT
from tennis_analytics.database.models import Base


def make_session_factory():
    (PROJECT_ROOT / "data").mkdir(parents=True, exist_ok=True)
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)