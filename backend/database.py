from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from backend.config import DATABASE_URL

# Setup SQLAlchemy engine (with robust SQLite fallback for zero-configuration testing)
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL, connect_args={"check_same_thread": False}
    )
else:
    try:
        engine = create_engine(
            DATABASE_URL,
            pool_size=10,
            max_overflow=20,
            pool_recycle=1800,
            pool_pre_ping=True
        )
    except Exception as e:
        print(f"Warning: Failed to connect to MySQL database ({DATABASE_URL}). Details: {e}")
        print("Falling back to local SQLite database for runnability.")
        sqlite_fallback = "sqlite:///./complaint_db.db"
        engine = create_engine(
            sqlite_fallback, connect_args={"check_same_thread": False}
        )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency to get DB session in FastAPI path operations
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
