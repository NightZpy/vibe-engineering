"""
Storage package initialization
"""
from .file_manager import FileManager
from .parsers import PDFParser, EPUBParser

__all__ = ['FileManager', 'PDFParser', 'EPUBParser']
