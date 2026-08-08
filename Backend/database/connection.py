import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from typing import Generator

# Support for Supabase format strings which might begin with 'postgres://' instead of 'postgresql://'
db_url = os.getenv("DATABASE_URL", "")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

if db_url:
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
else:
    engine = None
    SessionLocal = None

Base = declarative_base()

def get_db() -> Generator:
    if not SessionLocal:
        raise RuntimeError("DATABASE_URL environment variable is not set or properly configured.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
