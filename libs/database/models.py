"""
Database models for Book Translation System
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Enum, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class BookStatus(str, enum.Enum):
    """Status enum for books"""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Book(Base):
    """Book model to track uploaded books and their translation status"""
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_path = Column(String(512), nullable=False)
    translated_path = Column(String(512), nullable=True)
    
    # Translation details
    source_language = Column(String(10), default="en")
    target_language = Column(String(10), nullable=False)
    
    # Status tracking
    status = Column(Enum(BookStatus), default=BookStatus.QUEUED, nullable=False, index=True)
    progress = Column(Float, default=0.0)  # 0.0 to 100.0
    
    # Metadata
    total_chunks = Column(Integer, default=0)
    processed_chunks = Column(Integer, default=0)
    total_words = Column(Integer, nullable=True)
    total_tokens = Column(Integer, nullable=True)
    
    # Error handling
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    translation_jobs = relationship("TranslationJob", back_populates="book", cascade="all, delete-orphan")
    chunks = relationship("Chunk", back_populates="book", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('ix_books_status_created', 'status', 'created_at'),
    )

    def __repr__(self):
        return f"<Book(id={self.id}, filename='{self.filename}', status='{self.status}')>"


class TranslationJob(Base):
    """Translation job model to track RQ jobs"""
    __tablename__ = "translation_jobs"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False, index=True)
    job_id = Column(String(255), nullable=False, unique=True, index=True)
    
    # Status
    status = Column(String(50), nullable=False)  # queued, started, finished, failed, cancelled
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    
    # Relationships
    book = relationship("Book", back_populates="translation_jobs")

    def __repr__(self):
        return f"<TranslationJob(id={self.id}, job_id='{self.job_id}', status='{self.status}')>"


class Chunk(Base):
    """Chunk model to store individual text chunks and their translations"""
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False, index=True)
    
    # Chunk details
    index = Column(Integer, nullable=False)  # Order in the book
    chapter_number = Column(Integer, nullable=True)
    chapter_title = Column(String(512), nullable=True)
    
    # Content
    text = Column(Text, nullable=False)
    translated_text = Column(Text, nullable=True)
    
    # Metadata
    tokens = Column(Integer, nullable=True)
    words = Column(Integer, nullable=True)
    has_overlap = Column(Integer, default=0)  # Boolean: 0 or 1
    
    # Context
    previous_context = Column(Text, nullable=True)  # Overlap from previous chunk
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    translated_at = Column(DateTime, nullable=True)
    
    # Relationships
    book = relationship("Book", back_populates="chunks")
    
    # Indexes
    __table_args__ = (
        Index('ix_chunks_book_index', 'book_id', 'index'),
    )

    def __repr__(self):
        return f"<Chunk(id={self.id}, book_id={self.book_id}, index={self.index})>"
