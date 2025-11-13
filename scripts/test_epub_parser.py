"""
Test script for EPUB parser
"""
import sys
from libs.storage import EPUBParser

def test_epub_parser(file_path: str):
    """Test EPUB parser with a file"""
    
    print("=" * 50)
    print("Testing EPUB Parser")
    print("=" * 50)
    
    # Test 1: Get EPUB info
    print(f"\n1. Getting EPUB info from: {file_path}")
    try:
        info = EPUBParser.get_epub_info(file_path)
        print("   ✓ EPUB info retrieved:")
        for key, value in info.items():
            print(f"     - {key}: {value}")
    except Exception as e:
        print(f"   ✗ Failed to get EPUB info: {e}")
        return
    
    # Test 2: Extract text
    print("\n2. Extracting text from EPUB...")
    try:
        text = EPUBParser.extract_text_from_epub(file_path)
        print(f"   ✓ Text extracted successfully")
        print(f"   - Total characters: {len(text)}")
        print(f"   - Total words: {len(text.split())}")
        print(f"\n   Preview (first 500 chars):")
        print(f"   {text[:500]}...")
    except Exception as e:
        print(f"   ✗ Failed to extract text: {e}")
    
    print("\n" + "=" * 50)
    print("EPUB parser tests completed!")
    print("=" * 50)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_epub_parser.py <path_to_epub>")
        sys.exit(1)
    
    test_epub_parser(sys.argv[1])
