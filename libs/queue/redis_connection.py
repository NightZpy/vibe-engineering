"""
Redis connection manager
"""
import redis
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class RedisConnection:
    """Singleton class for managing Redis connections"""
    
    _instance = None
    _redis_client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._redis_client is None:
            self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize Redis connection"""
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        
        try:
            # Parse Redis URL and create connection
            self._redis_client = redis.from_url(
                redis_url,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            
            # Test connection
            self._redis_client.ping()
            print(f"✓ Redis connection established: {redis_url}")
            
        except redis.ConnectionError as e:
            print(f"✗ Failed to connect to Redis: {e}")
            raise
    
    def get_client(self) -> redis.Redis:
        """Get Redis client instance"""
        if self._redis_client is None:
            self._initialize_connection()
        return self._redis_client
    
    def health_check(self) -> bool:
        """Check if Redis connection is healthy"""
        try:
            return self._redis_client.ping()
        except Exception as e:
            print(f"Redis health check failed: {e}")
            return False
    
    def get_info(self) -> dict:
        """Get Redis server information"""
        try:
            info = self._redis_client.info()
            return {
                "version": info.get("redis_version"),
                "uptime_seconds": info.get("uptime_in_seconds"),
                "connected_clients": info.get("connected_clients"),
                "used_memory_mb": info.get("used_memory") / (1024 * 1024) if info.get("used_memory") else 0,
                "total_connections": info.get("total_connections_received"),
            }
        except Exception as e:
            return {"error": str(e)}
    
    def close(self):
        """Close Redis connection"""
        if self._redis_client:
            self._redis_client.close()
            self._redis_client = None


# Global Redis connection instance
redis_connection = RedisConnection()


def get_redis() -> redis.Redis:
    """
    Get Redis client instance
    
    Returns:
        redis.Redis: Redis client
    """
    return redis_connection.get_client()
