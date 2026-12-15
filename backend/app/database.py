from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from pathlib import Path
import os

class Base(DeclarativeBase):
    pass

def make_engine(url=None):
    url = url or os.getenv("DATABASE_URL", "sqlite:///./data/patients.db")
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    kwargs = {"pool_pre_ping": True}
    if url.startswith("postgresql"):
        kwargs.update({"pool_size": 2, "max_overflow": 3, "pool_recycle": 300})
    if url.startswith("sqlite:"):
        Path("data").mkdir(parents=True, exist_ok=True)
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(url, **kwargs)

def make_sessions(engine):
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
