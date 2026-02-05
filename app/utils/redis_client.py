"""
Redis client for managing online users and message broadcasting.
"""
import redis
from redis.exceptions import ConnectionError as RedisConnectionError
from typing import Set, Optional
from app.core.config import settings

# Create Redis connection with connection pool
try:
    redis_client = redis.from_url(
        settings.REDIS_URL, 
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=2,
        retry_on_timeout=True
    )
    # Test connection
    redis_client.ping()
    _redis_available = True
except (RedisConnectionError, Exception) as e:
    print(f"⚠️  Redis not available: {e}")
    print("   Continuing without Redis - online status will be unavailable")
    _redis_available = False
    redis_client = None


class RedisService:
    """Service for managing online users and presence in Redis."""
    
    @staticmethod
    def _check_redis():
        """Check if Redis is available."""
        if not _redis_available or redis_client is None:
            return False
        try:
            redis_client.ping()
            return True
        except (RedisConnectionError, Exception):
            return False
    
    @staticmethod
    def set_user_online(user_id: int, chat_id: Optional[int] = None) -> None:
        """Mark a user as online. Optionally set them as online in a specific chat."""
        if not RedisService._check_redis():
            return
        try:
            redis_client.sadd("online_users", str(user_id))
            if chat_id:
                redis_client.sadd(f"chat:{chat_id}:online", str(user_id))
                # Set expiration for chat presence (5 minutes)
                redis_client.expire(f"chat:{chat_id}:online", 300)
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in set_user_online: {e}")
    
    @staticmethod
    def set_user_offline(user_id: int, chat_id: Optional[int] = None) -> None:
        """Mark a user as offline. Optionally remove them from a specific chat."""
        if not RedisService._check_redis():
            return
        try:
            redis_client.srem("online_users", str(user_id))
            if chat_id:
                redis_client.srem(f"chat:{chat_id}:online", str(user_id))
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in set_user_offline: {e}")
    
    @staticmethod
    def is_user_online(user_id: int) -> bool:
        """Check if a user is online."""
        if not RedisService._check_redis():
            return False  # Return False if Redis is unavailable
        try:
            return redis_client.sismember("online_users", str(user_id))
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in is_user_online: {e}")
            return False
    
    @staticmethod
    def get_online_users_in_chat(chat_id: int) -> Set[str]:
        """Get all online users in a specific chat."""
        if not RedisService._check_redis():
            return set()
        try:
            return redis_client.smembers(f"chat:{chat_id}:online")
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in get_online_users_in_chat: {e}")
            return set()
    
    @staticmethod
    def get_all_online_users() -> Set[str]:
        """Get all online users."""
        if not RedisService._check_redis():
            return set()
        try:
            return redis_client.smembers("online_users")
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in get_all_online_users: {e}")
            return set()
    
    @staticmethod
    def publish_message(chat_id: int, message: dict) -> None:
        """Publish a message to Redis pub/sub for broadcasting."""
        if not RedisService._check_redis():
            return
        try:
            redis_client.publish(f"chat:{chat_id}", str(message))
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in publish_message: {e}")
    
    @staticmethod
    def set_typing(user_id: int, chat_id: int, is_typing: bool = True) -> None:
        """Set typing indicator for a user in a chat."""
        if not RedisService._check_redis():
            return
        try:
            if is_typing:
                redis_client.setex(f"chat:{chat_id}:typing:{user_id}", 5, "1")
            else:
                redis_client.delete(f"chat:{chat_id}:typing:{user_id}")
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in set_typing: {e}")
    
    @staticmethod
    def get_typing_users(chat_id: int) -> Set[str]:
        """Get all users currently typing in a chat."""
        if not RedisService._check_redis():
            return set()
        try:
            pattern = f"chat:{chat_id}:typing:*"
            keys = redis_client.keys(pattern)
            user_ids = set()
            for key in keys:
                user_id = key.split(":")[-1]
                user_ids.add(user_id)
            return user_ids
        except (RedisConnectionError, Exception) as e:
            print(f"⚠️  Redis error in get_typing_users: {e}")
            return set()


redis_service = RedisService()
