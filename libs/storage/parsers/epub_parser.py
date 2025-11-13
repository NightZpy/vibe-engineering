"""
EPUB Parser for extracting text from EPUB files
"""
from typing import Optional
from pathlib import Path
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup


class EPUBParser:
    """Parser for extracting text from EPUB files"""
    
    @staticmethod
    def extract_text_from_epub(file_path: str) -> str:
        """
        Extract text from EPUB file
        
        Args:
            file_path: Path to EPUB file
            
        Returns:
            str: Extracted text content
            
        Raises:
            FileNotFoundError: If file doesn't exist
            Exception: If EPUB is corrupted or cannot be read
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"EPUB file not found: {file_path}")
        
        try:
            # Read EPUB file
            book = epub.read_epub(file_path)
            
            text_content = []
            
            # Extract text from each document item
            for item in book.get_items():
                # Only process document items (skip images, CSS, etc.)
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    # Get content as bytes and decode
                    content = item.get_content()
                    
                    # Parse HTML content
                    soup = BeautifulSoup(content, 'html.parser')
                    
                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    # Get text
                    text = soup.get_text()
                    
                    # Clean up text
                    lines = (line.strip() for line in text.splitlines())
                    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                    text = '\n'.join(chunk for chunk in chunks if chunk)
                    
                    if text:
                        text_content.append(text)
            
            # Join all sections
            full_text = "\n\n".join(text_content)
            
            if not full_text.strip():
                raise Exception("No text could be extracted from EPUB")
            
            return full_text
        
        except Exception as e:
            raise Exception(f"Error parsing EPUB: {str(e)}")
    
    @staticmethod
    def get_epub_info(file_path: str) -> dict:
        """
        Get metadata information from EPUB
        
        Args:
            file_path: Path to EPUB file
            
        Returns:
            dict: EPUB metadata
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"EPUB file not found: {file_path}")
        
        try:
            book = epub.read_epub(file_path)
            
            # Get metadata
            info = {
                "title": book.get_metadata('DC', 'title'),
                "author": book.get_metadata('DC', 'creator'),
                "language": book.get_metadata('DC', 'language'),
                "publisher": book.get_metadata('DC', 'publisher'),
                "description": book.get_metadata('DC', 'description'),
            }
            
            # Extract first value from lists
            for key, value in info.items():
                if isinstance(value, list) and value:
                    info[key] = value[0][0] if value[0] else "Unknown"
                elif not value:
                    info[key] = "Unknown"
            
            # Count items
            document_items = [item for item in book.get_items() if item.get_type() == ebooklib.ITEM_DOCUMENT]
            info["num_chapters"] = len(document_items)
            
            return info
        
        except Exception as e:
            return {
                "error": f"Could not read EPUB metadata: {str(e)}"
            }
