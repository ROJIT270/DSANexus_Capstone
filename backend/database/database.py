import logging
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

logger = logging.getLogger("dsanexus_api")

# Load environment variables
load_dotenv()

DEFAULT_POSTGRES_URL = "postgresql://postgres:root@localhost:5432/capstoneBackend"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_POSTGRES_URL)

try:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    with engine.connect() as conn:
        logger.info(f"Successfully connected to PostgreSQL database: {DATABASE_URL.split('@')[-1] if '@' in DATABASE_URL else DATABASE_URL}")
except Exception as e:
    logger.critical(f"PostgreSQL connection failed: {e}")
    logger.critical("PostgreSQL service is not running or database 'capstoneBackend' does not exist.")
    logger.critical("Run 'sudo systemctl start postgresql' and ensure database 'capstoneBackend' exists.")
    raise RuntimeError(
        f"PostgreSQL Connection Error: {e}\n"
        "Please start PostgreSQL service using: 'sudo systemctl start postgresql'"
    ) from e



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