from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# SQLite needs check_same_thread=False for FastAPI; ignored by other DB drivers
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def upgrade_legacy_tables():
    """Add the nullable columns introduced after the first MVP schema."""
    for table, column, type_ in (
        ("farmers", "last_request_at", "TIMESTAMP"),
        ("interactions", "crop", "VARCHAR"),
    ):
        if column not in {item["name"] for item in inspect(engine).get_columns(table)}:
            with engine.begin() as connection:
                connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {type_}"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
