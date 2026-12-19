from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm.session import sessionmaker

from app.config import DATABASE_URL

if not DATABASE_URL:
    raise RuntimeError("Set DATABASE_URL in .env")

database_url = make_url(DATABASE_URL).set(drivername="postgresql+psycopg")
engine = create_engine(database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)