"""
Test script for database operations
"""
from libs.database import db_connection, get_db, BookRepository

def test_database():
    """Test database connection and basic operations"""
    
    print("=" * 50)
    print("Testing Database Connection and Operations")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing database health check...")
    if db_connection.health_check():
        print("   ✓ Database connection is healthy")
    else:
        print("   ✗ Database connection failed")
        return
    
    # Test 2: Create a book
    print("\n2. Creating a test book...")
    try:
        with get_db() as db:
            book = BookRepository.create(
                db=db,
                filename="test_book.pdf",
                original_path="/tmp/test_book.pdf",
                target_language="es",
                source_language="en"
            )
            print(f"   ✓ Book created with ID: {book.id}")
            print(f"   - Filename: {book.filename}")
            print(f"   - Status: {book.status}")
            print(f"   - Progress: {book.progress}%")
            
            book_id = book.id
    except Exception as e:
        print(f"   ✗ Failed to create book: {e}")
        return
    
    # Test 3: Get book by ID
    print("\n3. Retrieving book by ID...")
    try:
        with get_db() as db:
            book = BookRepository.get_by_id(db, book_id)
            if book:
                print(f"   ✓ Book retrieved successfully")
                print(f"   - ID: {book.id}")
                print(f"   - Filename: {book.filename}")
            else:
                print(f"   ✗ Book not found")
    except Exception as e:
        print(f"   ✗ Failed to retrieve book: {e}")
    
    # Test 4: Update progress
    print("\n4. Updating book progress...")
    try:
        with get_db() as db:
            success = BookRepository.update_progress(db, book_id, 50.0)
            if success:
                book = BookRepository.get_by_id(db, book_id)
                print(f"   ✓ Progress updated to {book.progress}%")
            else:
                print(f"   ✗ Failed to update progress")
    except Exception as e:
        print(f"   ✗ Error updating progress: {e}")
    
    # Test 5: Update status
    print("\n5. Updating book status...")
    try:
        from libs.database import BookStatus
        with get_db() as db:
            success = BookRepository.update_status(db, book_id, BookStatus.COMPLETED)
            if success:
                book = BookRepository.get_by_id(db, book_id)
                print(f"   ✓ Status updated to {book.status}")
            else:
                print(f"   ✗ Failed to update status")
    except Exception as e:
        print(f"   ✗ Error updating status: {e}")
    
    print("\n" + "=" * 50)
    print("Database tests completed!")
    print("=" * 50)


if __name__ == "__main__":
    test_database()
