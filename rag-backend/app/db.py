from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import DATABASE_URL


class Base(DeclarativeBase):
    pass


def _make_engine():
    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is not set. Point it at your Neon Postgres connection string."
        )
    return create_engine(DATABASE_URL, pool_pre_ping=True)


engine = _make_engine() if DATABASE_URL else None
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False) if engine else None


def get_db():
    if SessionLocal is None:
        raise RuntimeError(
            "DATABASE_URL is not set. Point it at your Neon Postgres connection string."
        )

    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
