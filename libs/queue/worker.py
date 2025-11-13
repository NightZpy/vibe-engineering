"""
RQ Worker configuration
"""
import os
import logging
from rq import Worker
from dotenv import load_dotenv

from .redis_connection import get_redis

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TranslationWorker:
    """Custom RQ Worker for translation jobs"""
    
    def __init__(self, queue_names=None):
        """
        Initialize worker
        
        Args:
            queue_names: List of queue names to listen to
        """
        if queue_names is None:
            queue_names = ['translation']
        
        self.redis_conn = get_redis()
        self.queue_names = queue_names
        
        # Create worker instance
        self.worker = Worker(
            queues=queue_names,
            connection=self.redis_conn,
            name=f"translation-worker-{os.getpid()}"
        )
    
    def run(self):
        """Start the worker"""
        logger.info(f"Starting worker for queues: {self.queue_names}")
        
        try:
            self.worker.work(
                with_scheduler=True,
                logging_level=logging.INFO
            )
        except KeyboardInterrupt:
            logger.info("Worker stopped by user")
        except Exception as e:
            logger.error(f"Worker error: {e}")
            raise


def start_worker(queue_names=None):
    """
    Start a translation worker
    
    Args:
        queue_names: List of queue names to listen to
    """
    worker = TranslationWorker(queue_names=queue_names)
    worker.run()


if __name__ == "__main__":
    # Run worker if executed directly
    start_worker()
