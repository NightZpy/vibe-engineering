"""
Database connection and session management
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
from typing import Generator
import os
from dotenv import load_dotenv

load_dotenv()


class DatabaseConnection:
    """Singleton class for managing database connections"""
    
    _instance = None
    _engine = None
    _session_factory = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._engine is None:
            self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize SQLAlchemy engine with connection pooling"""
        database_url = os.getenv("DATABASE_URL", "postgresql://book_translator:password@localhost:5432/book_translator")
        
        self._engine = create_engine(
            database_url,
            poolclass=QueuePool,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,  # Enable connection health checks
            echo=os.getenv("DEBUG", "False").lower() == "true"
        )
        
        self._session_factory = sessionmaker(
            bind=self._engine,
            autocommit=False,
            autoflush=False
        )
    
    def get_engine(self):
        """Get SQLAlchemy engine"""
        return self._engine
    
    def get_session_factory(self):
        """Get session factory"""
        return self._session_factory
    
    def health_check(self) -> bool:
        """Check if database connection is healthy"""
        try:
            with self._engine.connect() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception as e:
            print(f"Database health check failed: {e}")
            return False


# Global database connection instance
db_connection = DatabaseConnection()


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """
    Context manager for database sessions
    
    Usage:
        with get_db() as db:
            # do database operations
            db.add(book)
            db.commit()
    """
    session_factory = db_connection.get_session_factory()
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db_session() -> Session:
    """
    Get a new database session (for dependency injection in FastAPI)
    
    Usage in FastAPI:
        @app.get("/books")
        def get_books(db: Session = Depends(get_db_session)):
            return db.query(Book).all()
    """
    session_factory = db_connection.get_session_factory()
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
