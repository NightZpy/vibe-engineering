"""
Test script for queue system
"""
from libs.queue import redis_connection, JobManager
from libs.database import db_connection, get_db, BookRepository
from libs.storage import FileManager
import time

def test_queue():
    """Test queue system and job management"""
    
    print("=" * 50)
    print("Testing Queue System")
    print("=" * 50)
    
    # Test 1: Redis health check
    print("\n1. Testing Redis connection...")
    if redis_connection.health_check():
        print("   ✓ Redis connection is healthy")
        info = redis_connection.get_info()
        print(f"   - Redis version: {info.get('version', 'unknown')}")
    else:
        print("   ✗ Redis connection failed")
        return
    
    # Test 2: Create a test book in DB
    print("\n2. Creating test book in database...")
    try:
        with get_db() as db:
            book = BookRepository.create(
                db=db,
                filename="test_queue_book.pdf",
                original_path="/tmp/test_queue_book.pdf",
                target_language="es"
            )
            book_id = book.id
            print(f"   ✓ Test book created with ID: {book_id}")
    except Exception as e:
        print(f"   ✗ Failed to create test book: {e}")
        return
    
    # Test 3: Enqueue a job
    print("\n3. Enqueueing translation job...")
    try:
        job_manager = JobManager()
        job_id = job_manager.enqueue_translation(
            book_id=book_id,
            file_path="/tmp/test_queue_book.pdf",
            target_language="es"
        )
        print(f"   ✓ Job enqueued with ID: {job_id}")
    except Exception as e:
        print(f"   ✗ Failed to enqueue job: {e}")
        return
    
    # Test 4: Check job status
    print("\n4. Checking job status...")
    try:
        status = job_manager.get_job_status(job_id)
        if status:
            print(f"   ✓ Job status retrieved:")
            print(f"     - Job ID: {status['job_id']}")
            print(f"     - Status: {status['status']}")
            print(f"     - Created at: {status['created_at']}")
        else:
            print(f"   ✗ Could not retrieve job status")
    except Exception as e:
        print(f"   ✗ Error getting job status: {e}")
    
    # Test 5: Get queue stats
    print("\n5. Getting queue statistics...")
    try:
        stats = job_manager.get_queue_stats()
        print(f"   ✓ Queue stats:")
        print(f"     - Queued: {stats.get('queued', 0)}")
        print(f"     - Started: {stats.get('started', 0)}")
        print(f"     - Finished: {stats.get('finished', 0)}")
        print(f"     - Failed: {stats.get('failed', 0)}")
        print(f"     - Total: {stats.get('total_jobs', 0)}")
    except Exception as e:
        print(f"   ✗ Error getting queue stats: {e}")
    
    # Test 6: Cancel the job (since we don't have a worker running)
    print("\n6. Cancelling test job...")
    try:
        success = job_manager.cancel_job(job_id)
        if success:
            print(f"   ✓ Job cancelled successfully")
        else:
            print(f"   ℹ Job may have already started or finished")
    except Exception as e:
        print(f"   ✗ Error cancelling job: {e}")
    
    print("\n" + "=" * 50)
    print("Queue tests completed!")
    print("=" * 50)
    print("\nNote: To test actual job processing, start a worker:")
    print("  python -m libs.queue.worker")


if __name__ == "__main__":
    test_queue()
