from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from src.config import settings

# Configuración del motor de SQLAlchemy (Modo síncrono para simplicidad del MVP)
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Fábrica de sesiones para interactuar con la base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base de la que heredarán todos los modelos de tablas (Tablas de usuarios, documentos, etc.)
Base = declarative_base()


def init_db():
    """Inicializa la base de datos activando pgvector y creando las tablas."""
    with engine.connect() as conn:
        # Habilitamos explícitamente la extensión de vectores en PostgreSQL
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        conn.commit()

    # Crea todas las tablas que hereden de 'Base' (lo usaremos en el siguiente paso)
    Base.metadata.create_all(bind=engine)


def get_db():
    """Generador de sesiones para inyectar en los endpoints de FastAPI."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
