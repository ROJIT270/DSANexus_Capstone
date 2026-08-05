import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

logger = logging.getLogger("dsanexus_api")

POSTGRES_URL = "postgresql://postgres:root@localhost:5432/capstoneBackend"
SQLITE_URL = "sqlite:///./capstoneBackend.db"

try:
    # Try PostgreSQL connection first
    engine = create_engine(POSTGRES_URL)
    with engine.connect() as conn:
        logger.info("Connected to PostgreSQL database: capstoneBackend")
except Exception as e:
    logger.warning(f"PostgreSQL connection unavailable ({e}). Falling back to local SQLite database.")
    engine = create_engine(SQLITE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()