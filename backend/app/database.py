from __future__ import annotations

from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import PROJECT_ROOT, settings


def _normalize_db_url(url: str) -> str:
    """Ensure relative SQLite URLs resolve cleanly and parent directories exist."""
    if url.startswith("sqlite:///"):
        raw_path = url[len("sqlite:///") :]
        if raw_path != ":memory:":
            p = Path(raw_path)
            if not p.is_absolute():
                p = (PROJECT_ROOT / "backend" / raw_path).resolve()
            p.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{p.as_posix()}"
    return url


SQLALCHEMY_DATABASE_URL = _normalize_db_url(settings.DATABASE_URL)

connect_args = {"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
