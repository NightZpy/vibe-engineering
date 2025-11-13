"""
Database repositories for data access layer
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from .models import Book, Chunk, TranslationJob, BookStatus


class BookRepository:
    """Repository for Book operations"""
    
    @staticmethod
    def create(
        db: Session,
        filename: str,
        original_path: str,
        target_language: str,
        source_language: str = "en"
    ) -> Book:
        """Create a new book record"""
        book = Book(
            filename=filename,
            original_path=original_path,
            target_language=target_language,
            source_language=source_language,
            status=BookStatus.QUEUED,
            progress=0.0
        )
        db.add(book)
        db.commit()
        db.refresh(book)
        return book
    
    @staticmethod
    def get_by_id(db: Session, book_id: int) -> Optional[Book]:
        """Get book by ID"""
        return db.query(Book).filter(Book.id == book_id).first()
    
    @staticmethod
    def get_all(db: Session, limit: int = 100, offset: int = 0) -> List[Book]:
        """Get all books with pagination"""
        return db.query(Book).order_by(Book.created_at.desc()).limit(limit).offset(offset).all()
    
    @staticmethod
    def get_by_status(db: Session, status: BookStatus, limit: int = 100) -> List[Book]:
        """Get books by status"""
        return db.query(Book).filter(Book.status == status).order_by(Book.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def update_status(db: Session, book_id: int, status: BookStatus, error_message: Optional[str] = None) -> bool:
        """Update book status"""
        book = db.query(Book).filter(Book.id == book_id).first()
        if not book:
            return False
        
        book.status = status
        book.updated_at = datetime.utcnow()
        
        if error_message:
            book.error_message = error_message
        
        if status == BookStatus.COMPLETED:
            book.completed_at = datetime.utcnow()
            book.progress = 100.0
        
        db.commit()
        return True
    
    @staticmethod
    def update_progress(db: Session, book_id: int, progress: float, processed_chunks: int = None) -> bool:
        """Update book processing progress"""
        book = db.query(Book).filter(Book.id == book_id).first()
        if not book:
            return False
        
        book.progress = min(progress, 100.0)
        book.updated_at = datetime.utcnow()
        
        if processed_chunks is not None:
            book.processed_chunks = processed_chunks
        
        db.commit()
        return True
    
    @staticmethod
    def update_translated_path(db: Session, book_id: int, translated_path: str) -> bool:
        """Update path to translated file"""
        book = db.query(Book).filter(Book.id == book_id).first()
        if not book:
            return False
        
        book.translated_path = translated_path
        book.updated_at = datetime.utcnow()
        db.commit()
        return True
    
    @staticmethod
    def update_metadata(db: Session, book_id: int, total_chunks: int, total_words: int = None, total_tokens: int = None) -> bool:
        """Update book metadata"""
        book = db.query(Book).filter(Book.id == book_id).first()
        if not book:
            return False
        
        book.total_chunks = total_chunks
        if total_words:
            book.total_words = total_words
        if total_tokens:
            book.total_tokens = total_tokens
        
        book.updated_at = datetime.utcnow()
        db.commit()
        return True
    
    @staticmethod
    def delete(db: Session, book_id: int) -> bool:
        """Delete a book (soft delete by marking as cancelled)"""
        book = db.query(Book).filter(Book.id == book_id).first()
        if not book:
            return False
        
        book.status = BookStatus.CANCELLED
        book.updated_at = datetime.utcnow()
        db.commit()
        return True


class ChunkRepository:
    """Repository for Chunk operations"""
    
    @staticmethod
    def bulk_create(db: Session, chunks_data: List[dict]) -> List[Chunk]:
        """Bulk create chunks"""
        chunks = []
        for chunk_data in chunks_data:
            chunk = Chunk(**chunk_data)
            chunks.append(chunk)
        
        db.bulk_save_objects(chunks)
        db.commit()
        return chunks
    
    @staticmethod
    def get_by_book_id(db: Session, book_id: int) -> List[Chunk]:
        """Get all chunks for a book, ordered by index"""
        return db.query(Chunk).filter(Chunk.book_id == book_id).order_by(Chunk.index).all()
    
    @staticmethod
    def get_by_id(db: Session, chunk_id: int) -> Optional[Chunk]:
        """Get chunk by ID"""
        return db.query(Chunk).filter(Chunk.id == chunk_id).first()
    
    @staticmethod
    def update_translation(db: Session, chunk_id: int, translated_text: str) -> bool:
        """Update chunk translation"""
        chunk = db.query(Chunk).filter(Chunk.id == chunk_id).first()
        if not chunk:
            return False
        
        chunk.translated_text = translated_text
        chunk.translated_at = datetime.utcnow()
        db.commit()
        return True
    
    @staticmethod
    def get_untranslated_chunks(db: Session, book_id: int) -> List[Chunk]:
        """Get chunks that haven't been translated yet"""
        return db.query(Chunk).filter(
            Chunk.book_id == book_id,
            Chunk.translated_text.is_(None)
        ).order_by(Chunk.index).all()
    
    @staticmethod
    def count_by_book(db: Session, book_id: int) -> int:
        """Count total chunks for a book"""
        return db.query(Chunk).filter(Chunk.book_id == book_id).count()
    
    @staticmethod
    def count_translated(db: Session, book_id: int) -> int:
        """Count translated chunks for a book"""
        return db.query(Chunk).filter(
            Chunk.book_id == book_id,
            Chunk.translated_text.isnot(None)
        ).count()


class TranslationJobRepository:
    """Repository for TranslationJob operations"""
    
    @staticmethod
    def create(db: Session, book_id: int, job_id: str) -> TranslationJob:
        """Create a new translation job record"""
        job = TranslationJob(
            book_id=book_id,
            job_id=job_id,
            status="queued"
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        return job
    
    @staticmethod
    def get_by_job_id(db: Session, job_id: str) -> Optional[TranslationJob]:
        """Get job by RQ job ID"""
        return db.query(TranslationJob).filter(TranslationJob.job_id == job_id).first()
    
    @staticmethod
    def get_by_book_id(db: Session, book_id: int) -> List[TranslationJob]:
        """Get all jobs for a book"""
        return db.query(TranslationJob).filter(TranslationJob.book_id == book_id).order_by(TranslationJob.created_at.desc()).all()
    
    @staticmethod
    def update_status(db: Session, job_id: str, status: str, error_message: Optional[str] = None) -> bool:
        """Update job status"""
        job = db.query(TranslationJob).filter(TranslationJob.job_id == job_id).first()
        if not job:
            return False
        
        job.status = status
        
        if status == "started" and not job.started_at:
            job.started_at = datetime.utcnow()
        elif status in ["finished", "failed", "cancelled"]:
            job.finished_at = datetime.utcnow()
        
        if error_message:
            job.error_message = error_message
        
        db.commit()
        return True
