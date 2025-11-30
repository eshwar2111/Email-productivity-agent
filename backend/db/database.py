"""
Database Connection & Session Management
Location: backend/db/database.py
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from typing import Generator
from dotenv import load_dotenv
import os

load_dotenv()

# Database URL
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./data/emails.db')

# Create SQLAlchemy engine
# For SQLite, we use StaticPool to avoid threading issues
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for FastAPI to get database session
    
    Usage in routes:
        from fastapi import Depends
        from backend.db.database import get_db
        
        @app.get("/emails")
        async def get_emails(db: Session = Depends(get_db)):
            return db.query(Email).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database - creates all tables
    Call this once at app startup
    """
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")


if __name__ == "__main__":
    init_db()
