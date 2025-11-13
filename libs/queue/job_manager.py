"""
Job Manager for handling translation jobs with RQ (Redis Queue)
"""
from typing import Optional, Dict, Any
from rq import Queue, Job
from rq.job import JobStatus
from datetime import timedelta
import os
from dotenv import load_dotenv

from .redis_connection import get_redis

load_dotenv()


class JobManager:
    """Manages translation jobs using Redis Queue"""
    
    def __init__(self):
        """Initialize JobManager with Redis connection"""
        self.redis_conn = get_redis()
        
        # Create RQ queue
        self.queue = Queue(
            name='translation',
            connection=self.redis_conn,
            default_timeout=int(os.getenv("WORKER_TIMEOUT", "7200"))  # 2 hours default
        )
    
    def enqueue_translation(
        self,
        book_id: int,
        file_path: str,
        target_language: str,
        source_language: str = "en"
    ) -> str:
        """
        Enqueue a translation job
        
        Args:
            book_id: Book ID
            file_path: Path to uploaded file
            target_language: Target language code
            source_language: Source language code
            
        Returns:
            str: Job ID
        """
        from .tasks import process_book_translation
        
        job = self.queue.enqueue(
            process_book_translation,
            book_id=book_id,
            file_path=file_path,
            target_language=target_language,
            source_language=source_language,
            job_timeout=int(os.getenv("WORKER_TIMEOUT", "7200")),
            failure_ttl=86400,  # Keep failed jobs for 24 hours
            result_ttl=86400,   # Keep results for 24 hours
        )
        
        return job.id
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a job
        
        Args:
            job_id: Job ID
            
        Returns:
            dict: Job status information, or None if job not found
        """
        try:
            job = Job.fetch(job_id, connection=self.redis_conn)
            
            status_info = {
                "job_id": job.id,
                "status": job.get_status(),
                "created_at": job.created_at.isoformat() if job.created_at else None,
                "started_at": job.started_at.isoformat() if job.started_at else None,
                "ended_at": job.ended_at.isoformat() if job.ended_at else None,
            }
            
            # Add result if finished
            if job.is_finished:
                status_info["result"] = job.result
            
            # Add error if failed
            if job.is_failed:
                status_info["error"] = str(job.exc_info) if job.exc_info else "Unknown error"
            
            # Add progress if available (custom meta)
            if job.meta:
                status_info["meta"] = job.meta
            
            return status_info
        
        except Exception as e:
            print(f"Error fetching job {job_id}: {e}")
            return None
    
    def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a job
        
        Args:
            job_id: Job ID
            
        Returns:
            bool: True if cancelled successfully
        """
        try:
            job = Job.fetch(job_id, connection=self.redis_conn)
            
            # Can only cancel queued or started jobs
            if job.get_status() in [JobStatus.QUEUED, JobStatus.STARTED]:
                job.cancel()
                return True
            
            return False
        
        except Exception as e:
            print(f"Error cancelling job {job_id}: {e}")
            return False
    
    def retry_job(self, job_id: str) -> Optional[str]:
        """
        Retry a failed job
        
        Args:
            job_id: Original job ID
            
        Returns:
            str: New job ID, or None if failed
        """
        try:
            old_job = Job.fetch(job_id, connection=self.redis_conn)
            
            # Only retry failed jobs
            if not old_job.is_failed:
                return None
            
            # Get original arguments
            func = old_job.func
            args = old_job.args
            kwargs = old_job.kwargs
            
            # Enqueue new job
            new_job = self.queue.enqueue(
                func,
                *args,
                **kwargs,
                job_timeout=int(os.getenv("WORKER_TIMEOUT", "7200")),
            )
            
            return new_job.id
        
        except Exception as e:
            print(f"Error retrying job {job_id}: {e}")
            return None
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """
        Get queue statistics
        
        Returns:
            dict: Queue statistics
        """
        try:
            # Get counts for different job statuses
            queued = len(self.queue)
            
            # Get registry counts
            from rq.registry import (
                StartedJobRegistry,
                FinishedJobRegistry,
                FailedJobRegistry,
                DeferredJobRegistry
            )
            
            started_registry = StartedJobRegistry(queue=self.queue)
            finished_registry = FinishedJobRegistry(queue=self.queue)
            failed_registry = FailedJobRegistry(queue=self.queue)
            deferred_registry = DeferredJobRegistry(queue=self.queue)
            
            return {
                "queued": queued,
                "started": len(started_registry),
                "finished": len(finished_registry),
                "failed": len(failed_registry),
                "deferred": len(deferred_registry),
                "total_jobs": queued + len(started_registry) + len(finished_registry) + len(failed_registry),
            }
        
        except Exception as e:
            print(f"Error getting queue stats: {e}")
            return {
                "error": str(e)
            }
    
    def clear_queue(self) -> bool:
        """
        Clear all jobs from queue (use with caution!)
        
        Returns:
            bool: True if cleared successfully
        """
        try:
            self.queue.empty()
            return True
        except Exception as e:
            print(f"Error clearing queue: {e}")
            return False
