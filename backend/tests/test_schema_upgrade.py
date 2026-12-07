from sqlalchemy import create_engine, inspect, text
from sqlalchemy.dialects import postgresql
from sqlalchemy.types import DateTime

from app import main


def test_schema_upgrade_adds_reminder_columns_and_backfills_activity(monkeypatch):
    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE datasets (id VARCHAR(36) PRIMARY KEY, updated_at DATETIME)"
        ))
        connection.execute(text(
            "INSERT INTO datasets (id, updated_at) VALUES ('dataset-1', '2026-12-01 12:00:00')"
        ))

    monkeypatch.setattr(main, "engine", engine)
    main._ensure_schema_columns()

    with engine.connect() as connection:
        columns = {column["name"] for column in inspect(connection).get_columns("datasets")}
        dataset = connection.execute(
            text("SELECT last_accessed_at, retention_reminded_at FROM datasets WHERE id = 'dataset-1'")
        ).one()

    assert "last_accessed_at" in columns
    assert "retention_reminded_at" in columns
    assert dataset.last_accessed_at == "2026-12-01 12:00:00"
    assert dataset.retention_reminded_at is None
    engine.dispose()


def test_timezone_datetime_type_compiles_for_postgresql():
    assert str(DateTime(timezone=True).compile(dialect=postgresql.dialect())) == "TIMESTAMP WITH TIME ZONE"
