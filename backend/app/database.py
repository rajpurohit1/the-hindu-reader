
import ssl

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from .config import settings

database_url = settings.database_url

if database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

elif database_url.startswith("postgresql+pg8000"):
    connect_args = {
        "ssl_context": ssl.create_default_context()
    }

else:
    connect_args = {}

engine = create_engine(
    database_url,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
