"""SQLAlchemy engine and schema setup."""

from pathlib import Path

from sqlalchemy import Engine, create_engine

from etl.config import DB_URL, PROJECT_ROOT


def get_engine() -> Engine:
    return create_engine(DB_URL, pool_pre_ping=True)


def ensure_schema(engine: Engine) -> None:
    schema_path = PROJECT_ROOT / "sql" / "schema.sql"
    schema_sql = schema_path.read_text(encoding="utf-8")
    with engine.begin() as connection:
        connection.exec_driver_sql(schema_sql)