"""
File Manager for handling file storage operations
"""
import os
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class FileManager:
    """Manages file storage for books (uploads, processed, translations)"""
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize FileManager
        
        Args:
            storage_path: Base path for storage. Defaults to ./storage
        """
        self.storage_path = Path(storage_path or os.getenv("STORAGE_PATH", "./storage"))
        self.uploads_path = self.storage_path / "uploads"
        self.processed_path = self.storage_path / "processed"
        self.translations_path = self.storage_path / "translations"
        
        # Ensure directories exist
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure all storage directories exist"""
        for path in [self.uploads_path, self.processed_path, self.translations_path]:
            path.mkdir(parents=True, exist_ok=True)
    
    def save_upload(self, file_content: bytes, filename: str, book_id: int) -> str:
        """
        Save uploaded file to storage
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            book_id: Book ID for organizing files
            
        Returns:
            str: Absolute path to saved file
        """
        # Create book-specific directory
        book_dir = self.uploads_path / str(book_id)
        book_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file
        file_path = book_dir / filename
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return str(file_path.absolute())
    
    def save_upload_from_path(self, source_path: str, book_id: int) -> str:
        """
        Copy file from source path to upload storage
        
        Args:
            source_path: Path to source file
            book_id: Book ID for organizing files
            
        Returns:
            str: Absolute path to saved file
        """
        source = Path(source_path)
        if not source.exists():
            raise FileNotFoundError(f"Source file not found: {source_path}")
        
        # Create book-specific directory
        book_dir = self.uploads_path / str(book_id)
        book_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy file
        dest_path = book_dir / source.name
        shutil.copy2(source, dest_path)
        
        return str(dest_path.absolute())
    
    def get_file_path(self, book_id: int, file_type: str = "upload") -> Optional[str]:
        """
        Get path to file for a book
        
        Args:
            book_id: Book ID
            file_type: Type of file ('upload', 'processed', 'translation')
            
        Returns:
            str: Path to file directory, or None if not found
        """
        if file_type == "upload":
            base_path = self.uploads_path
        elif file_type == "processed":
            base_path = self.processed_path
        elif file_type == "translation":
            base_path = self.translations_path
        else:
            raise ValueError(f"Invalid file_type: {file_type}")
        
        book_dir = base_path / str(book_id)
        if book_dir.exists():
            return str(book_dir.absolute())
        return None
    
    def get_upload_file(self, book_id: int) -> Optional[str]:
        """
        Get the uploaded file path for a book
        
        Args:
            book_id: Book ID
            
        Returns:
            str: Full path to uploaded file, or None if not found
        """
        book_dir = self.uploads_path / str(book_id)
        if not book_dir.exists():
            return None
        
        # Find first file in directory (should only be one)
        files = list(book_dir.glob("*"))
        if files:
            return str(files[0].absolute())
        return None
    
    def save_translation(self, content: str, book_id: int, filename: str) -> str:
        """
        Save translated book content
        
        Args:
            content: Translated text content
            book_id: Book ID
            filename: Output filename
            
        Returns:
            str: Absolute path to saved translation
        """
        # Create book-specific directory
        book_dir = self.translations_path / str(book_id)
        book_dir.mkdir(parents=True, exist_ok=True)
        
        # Save translation
        file_path = book_dir / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(file_path.absolute())
    
    def save_processed_chunks(self, book_id: int, chunks_data: dict) -> str:
        """
        Save processed chunks as intermediate file
        
        Args:
            book_id: Book ID
            chunks_data: Dictionary containing chunks and metadata
            
        Returns:
            str: Path to saved file
        """
        import json
        
        # Create book-specific directory
        book_dir = self.processed_path / str(book_id)
        book_dir.mkdir(parents=True, exist_ok=True)
        
        # Save as JSON
        file_path = book_dir / "chunks.json"
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(chunks_data, f, ensure_ascii=False, indent=2)
        
        return str(file_path.absolute())
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a specific file
        
        Args:
            file_path: Path to file to delete
            
        Returns:
            bool: True if deleted successfully
        """
        path = Path(file_path)
        if path.exists() and path.is_file():
            path.unlink()
            return True
        return False
    
    def delete_book_files(self, book_id: int) -> bool:
        """
        Delete all files associated with a book
        
        Args:
            book_id: Book ID
            
        Returns:
            bool: True if deleted successfully
        """
        deleted = False
        
        for base_path in [self.uploads_path, self.processed_path, self.translations_path]:
            book_dir = base_path / str(book_id)
            if book_dir.exists():
                shutil.rmtree(book_dir)
                deleted = True
        
        return deleted
    
    def list_files(self, book_id: int) -> dict:
        """
        List all files associated with a book
        
        Args:
            book_id: Book ID
            
        Returns:
            dict: Dictionary with file types and their paths
        """
        files = {
            "uploads": [],
            "processed": [],
            "translations": []
        }
        
        # Check uploads
        upload_dir = self.uploads_path / str(book_id)
        if upload_dir.exists():
            files["uploads"] = [str(f.absolute()) for f in upload_dir.glob("*") if f.is_file()]
        
        # Check processed
        processed_dir = self.processed_path / str(book_id)
        if processed_dir.exists():
            files["processed"] = [str(f.absolute()) for f in processed_dir.glob("*") if f.is_file()]
        
        # Check translations
        translation_dir = self.translations_path / str(book_id)
        if translation_dir.exists():
            files["translations"] = [str(f.absolute()) for f in translation_dir.glob("*") if f.is_file()]
        
        return files
    
    def get_storage_stats(self) -> dict:
        """
        Get storage statistics
        
        Returns:
            dict: Storage statistics
        """
        def get_dir_size(path: Path) -> int:
            """Calculate total size of directory"""
            total = 0
            if path.exists():
                for item in path.rglob("*"):
                    if item.is_file():
                        total += item.stat().st_size
            return total
        
        return {
            "uploads_size_mb": get_dir_size(self.uploads_path) / (1024 * 1024),
            "processed_size_mb": get_dir_size(self.processed_path) / (1024 * 1024),
            "translations_size_mb": get_dir_size(self.translations_path) / (1024 * 1024),
            "total_size_mb": get_dir_size(self.storage_path) / (1024 * 1024)
        }
