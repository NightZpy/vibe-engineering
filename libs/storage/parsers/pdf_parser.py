"""
PDF Parser for extracting text from PDF files
"""
from typing import Optional
from pathlib import Path
import PyPDF2


class PDFParser:
    """Parser for extracting text from PDF files"""
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            str: Extracted text content
            
        Raises:
            FileNotFoundError: If file doesn't exist
            Exception: If PDF is corrupted or cannot be read
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        try:
            text_content = []
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Check if PDF is encrypted
                if pdf_reader.is_encrypted:
                    # Try to decrypt with empty password
                    try:
                        pdf_reader.decrypt('')
                    except:
                        raise Exception("PDF is password protected")
                
                # Extract text from each page
                total_pages = len(pdf_reader.pages)
                
                for page_num in range(total_pages):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    
                    if text:
                        # Clean up the text
                        text = text.strip()
                        if text:
                            text_content.append(text)
            
            # Join all pages
            full_text = "\n\n".join(text_content)
            
            if not full_text.strip():
                raise Exception("No text could be extracted from PDF")
            
            return full_text
        
        except PyPDF2.errors.PdfReadError as e:
            raise Exception(f"Corrupted or invalid PDF file: {str(e)}")
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
    
    @staticmethod
    def get_pdf_info(file_path: str) -> dict:
        """
        Get metadata information from PDF
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            dict: PDF metadata
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                info = {
                    "num_pages": len(pdf_reader.pages),
                    "is_encrypted": pdf_reader.is_encrypted,
                }
                
                # Try to get metadata
                if pdf_reader.metadata:
                    metadata = pdf_reader.metadata
                    info.update({
                        "title": metadata.get("/Title", "Unknown"),
                        "author": metadata.get("/Author", "Unknown"),
                        "subject": metadata.get("/Subject", "Unknown"),
                        "creator": metadata.get("/Creator", "Unknown"),
                    })
                
                return info
        
        except Exception as e:
            return {
                "error": f"Could not read PDF metadata: {str(e)}"
            }
