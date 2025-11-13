"""
RQ Tasks for book translation
"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def process_book_translation(
    book_id: int,
    file_path: str,
    target_language: str,
    source_language: str = "en"
) -> dict:
    """
    Main task to process book translation
    
    This is the entry point for the translation job that will:
    1. Parse the book file (PDF/EPUB)
    2. Chunk the text into processable segments
    3. Translate each chunk using LLM
    4. Assemble the translated book
    
    Args:
        book_id: Book ID in database
        file_path: Path to uploaded book file
        target_language: Target language code (e.g., 'es', 'fr')
        source_language: Source language code (default: 'en')
        
    Returns:
        dict: Result with status and output path
        
    Raises:
        Exception: If any step fails
    """
    logger.info(f"Starting translation job for book {book_id}")
    logger.info(f"File: {file_path}")
    logger.info(f"Languages: {source_language} -> {target_language}")
    
    try:
        # Import dependencies here to avoid circular imports
        from libs.database import get_db, BookRepository, BookStatus
        from libs.storage import FileManager, PDFParser, EPUBParser
        
        # Step 1: Update status to processing
        with get_db() as db:
            BookRepository.update_status(db, book_id, BookStatus.PROCESSING)
            logger.info(f"Book {book_id} status updated to PROCESSING")
        
        # Step 2: Parse the file
        logger.info("Step 1/4: Parsing book file...")
        file_manager = FileManager()
        
        # Determine file type and parse
        if file_path.lower().endswith('.pdf'):
            text = PDFParser.extract_text_from_pdf(file_path)
        elif file_path.lower().endswith('.epub'):
            text = EPUBParser.extract_text_from_epub(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path}")
        
        logger.info(f"Extracted {len(text)} characters from book")
        
        # Step 3: Update progress
        with get_db() as db:
            BookRepository.update_progress(db, book_id, 10.0)
        
        # TODO: Step 4: Chunk the text (Fase 2)
        logger.info("Step 2/4: Chunking text... (TODO in Fase 2)")
        chunks = []  # Placeholder
        
        with get_db() as db:
            BookRepository.update_progress(db, book_id, 25.0)
        
        # TODO: Step 5: Translate chunks (Fase 3)
        logger.info("Step 3/4: Translating chunks... (TODO in Fase 3)")
        
        with get_db() as db:
            BookRepository.update_progress(db, book_id, 75.0)
        
        # TODO: Step 6: Assemble translated book (Fase 3)
        logger.info("Step 4/4: Assembling translated book... (TODO in Fase 3)")
        
        # Placeholder: Save a dummy translation
        output_path = file_manager.save_translation(
            content=f"Translated version of book {book_id}\n\n{text[:500]}...",
            book_id=book_id,
            filename=f"translated_{book_id}.txt"
        )
        
        # Step 7: Update status to completed
        with get_db() as db:
            BookRepository.update_status(db, book_id, BookStatus.COMPLETED)
            BookRepository.update_translated_path(db, book_id, output_path)
            BookRepository.update_progress(db, book_id, 100.0)
        
        logger.info(f"Translation completed for book {book_id}")
        logger.info(f"Output saved to: {output_path}")
        
        return {
            "status": "completed",
            "book_id": book_id,
            "output_path": output_path,
            "message": "Translation completed successfully"
        }
    
    except Exception as e:
        logger.error(f"Translation failed for book {book_id}: {e}")
        
        # Update status to failed
        try:
            with get_db() as db:
                BookRepository.update_status(
                    db,
                    book_id,
                    BookStatus.FAILED,
                    error_message=str(e)
                )
        except Exception as db_error:
            logger.error(f"Failed to update book status: {db_error}")
        
        raise
