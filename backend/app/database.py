from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import settings

BASE_DIR = Path(__file__).resolve().parent.parent
database_url = make_url(settings.DATABASE_URL)
connect_args = {}

if database_url.get_backend_name() == "sqlite":
    database_path = database_url.database
    if database_path and database_path != ":memory:":
        db_path = Path(database_path)
        if not db_path.is_absolute():
            db_path = BASE_DIR / db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        database_url = database_url.set(database=str(db_path.resolve()))
    connect_args["check_same_thread"] = False
elif database_url.get_backend_name() != "postgresql":
    raise RuntimeError(f"Unsupported database backend: {database_url.get_backend_name()}")

engine = create_engine(database_url, connect_args=connect_args, echo=settings.DEBUG, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Alembic manages schema creation and updates; do not call create_all at app startup.
def init_db():
    from app import models  # noqa: F401
    return None
