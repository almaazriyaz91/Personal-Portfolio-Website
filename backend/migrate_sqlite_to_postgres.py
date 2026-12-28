"""One-time transactional import from backend/data/portfolio.db to PostgreSQL."""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import sys
from sqlalchemy import insert, text
from sqlalchemy.exc import SQLAlchemyError
from app.database import engine
from app.models import AdminUser, Project, Skill

SQLITE_PATH = Path(__file__).resolve().parent / "data" / "portfolio.db"
TABLES = (("skills", Skill), ("projects", Project), ("admin_users", AdminUser))
DATETIME_FIELDS = {"skills": ("created_at",), "projects": ("created_at", "updated_at"), "admin_users": ("created_at",)}

def parse_datetime(value):
    if value is None or isinstance(value, datetime):
        return value
    result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return result if result.tzinfo else result.replace(tzinfo=timezone.utc)

def main():
    if not SQLITE_PATH.is_file():
        raise FileNotFoundError(f"SQLite source database not found: {SQLITE_PATH}")
    source = sqlite3.connect(f"file:{SQLITE_PATH.as_posix()}?mode=ro", uri=True)
    source.row_factory = sqlite3.Row
    try:
        source_counts = {table: source.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0] for table, _ in TABLES}
        print("SQLite source counts:", source_counts)
        with engine.begin() as connection:
            for table, _ in TABLES:
                count = connection.execute(text(f'SELECT COUNT(*) FROM "{table}"')).scalar_one()
                if count:
                    raise RuntimeError(f"Destination table {table!r} is not empty ({count} rows); refusing to import.")
            for table, model in TABLES:
                rows = source.execute(f'SELECT * FROM "{table}" ORDER BY id').fetchall()
                records = []
                for row in rows:
                    record = dict(row)
                    for field in DATETIME_FIELDS.get(table, ()):
                        record[field] = parse_datetime(record[field])
                    records.append(record)
                if records:
                    connection.execute(insert(model), records)
                print(f"{table}: {len(records)} rows migrated")
            for table, _ in TABLES:
                connection.execute(text(
                    f"SELECT setval(pg_get_serial_sequence('public.{table}', 'id'), "
                    f"COALESCE((SELECT MAX(id) FROM public.{table}), 1), "
                    f"EXISTS(SELECT 1 FROM public.{table}))"
                ))
            destination_counts = {table: connection.execute(text(f'SELECT COUNT(*) FROM "{table}"')).scalar_one() for table, _ in TABLES}
            if destination_counts != source_counts:
                raise RuntimeError(f"Count verification failed: source={source_counts}, destination={destination_counts}")
        print("Verified PostgreSQL counts:", source_counts)
        print("Total records migrated:", sum(source_counts.values()))
        print("Migration completed successfully!")
    finally:
        source.close()

if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, SQLAlchemyError, RuntimeError, ValueError) as exc:
        print(f"MIGRATION FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
