from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from src.config import settings

# Config of the SQLAlchemy engine (Synchronous mode for simplicity of MVP)
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Session factory for interacting with the database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class from which all table models (user tables, document tables, etc.) will inherit
Base = declarative_base()


def init_db():
    """Initialize the database by activating pgvector and creating the tables."""
    with engine.connect() as conn:
        # Enable the vector extension in PostgreSQL
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        conn.commit()

    # Create all tables that inherit from 'Base' (we will use it in the next step)
    Base.metadata.create_all(bind=engine)


def get_db():
    """Session generator to inject into FastAPI endpoints."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
