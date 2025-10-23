import json
import redis
from typing import Optional, List
from src.config import config
from src.models.topic_models import SessionData


class RedisSessionStore:
    def __init__(self):
        self.redis_client = redis.Redis(
            host=config.REDIS_HOST,
            port=config.REDIS_PORT,
            db=config.REDIS_DB,
            decode_responses=True
        )
        self.expiry_seconds = config.SESSION_EXPIRY_SECONDS
        self.key_prefix = "session:"
    
    def _make_key(self, session_id: str) -> str:
        return f"{self.key_prefix}{session_id}"
    
    def save(self, session_id: str, data: SessionData) -> bool:
        try:
            key = self._make_key(session_id)
            value = json.dumps(data.to_dict())
            self.redis_client.setex(key, self.expiry_seconds, value)
            return True
        except Exception as e:
            print(f"[RedisSessionStore] Error saving session {session_id}: {e}")
            return False
    
    def get(self, session_id: str) -> Optional[SessionData]:
        try:
            key = self._make_key(session_id)
            value = self.redis_client.get(key)
            
            if value is None:
                return None
            
            data_dict = json.loads(value)
            return SessionData.from_dict(data_dict)
        except Exception as e:
            print(f"[RedisSessionStore] Error getting session {session_id}: {e}")
            return None
    
    def delete(self, session_id: str) -> bool:
        try:
            key = self._make_key(session_id)
            self.redis_client.delete(key)
            return True
        except Exception as e:
            print(f"[RedisSessionStore] Error deleting session {session_id}: {e}")
            return False
    
    def list_all(self) -> List[str]:
        try:
            pattern = f"{self.key_prefix}*"
            keys = self.redis_client.keys(pattern)
            session_ids = [key.replace(self.key_prefix, "") for key in keys]
            return session_ids
        except Exception as e:
            print(f"[RedisSessionStore] Error listing sessions: {e}")
            return []
    
    def clear(self) -> bool:
        try:
            pattern = f"{self.key_prefix}*"
            keys = self.redis_client.keys(pattern)
            if keys:
                self.redis_client.delete(*keys)
            return True
        except Exception as e:
            print(f"[RedisSessionStore] Error clearing sessions: {e}")
            return False
