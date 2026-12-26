from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from backend.core.config import settings

# Database Engine
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=settings.APP_DEBUG
)

# Database Session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base untuk seluruh model database
class Base(DeclarativeBase):
    pass

# Pengujian koneksi database
def test_database_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("Database connection successful!")
            print("Test query result:", result.scalar())
            print("Database name:", settings.DATABASE_NAME)

    except Exception as error:
        print("Database connection failed!")
        print("Error:", error)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    test_database_connection()