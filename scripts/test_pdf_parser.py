"""
Test script for PDF parser
"""
import sys
from libs.storage import PDFParser

def test_pdf_parser(file_path: str):
    """Test PDF parser with a file"""
    
    print("=" * 50)
    print("Testing PDF Parser")
    print("=" * 50)
    
    # Test 1: Get PDF info
    print(f"\n1. Getting PDF info from: {file_path}")
    try:
        info = PDFParser.get_pdf_info(file_path)
        print("   ✓ PDF info retrieved:")
        for key, value in info.items():
            print(f"     - {key}: {value}")
    except Exception as e:
        print(f"   ✗ Failed to get PDF info: {e}")
        return
    
    # Test 2: Extract text
    print("\n2. Extracting text from PDF...")
    try:
        text = PDFParser.extract_text_from_pdf(file_path)
        print(f"   ✓ Text extracted successfully")
        print(f"   - Total characters: {len(text)}")
        print(f"   - Total words: {len(text.split())}")
        print(f"\n   Preview (first 500 chars):")
        print(f"   {text[:500]}...")
    except Exception as e:
        print(f"   ✗ Failed to extract text: {e}")
    
    print("\n" + "=" * 50)
    print("PDF parser tests completed!")
    print("=" * 50)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_pdf_parser.py <path_to_pdf>")
        sys.exit(1)
    
    test_pdf_parser(sys.argv[1])
