from typing import List, Dict, Optional
import json
import redis
from ..core.config import settings

class MemoryService:
    def __init__(self):
        self.use_redis = False
        self.local_cache: Dict[str, List[Dict]] = {}
        
        try:
            # Attempt connection to Redis
            self.redis = redis.Redis(
                host=settings.REDIS_HOST, 
                port=settings.REDIS_PORT, 
                decode_responses=True,
                socket_connect_timeout=1
            )
            # Test ping
            if self.redis.ping():
                self.use_redis = True
                print("--- [INFO] Redis Session Store ACTIVE ---")
        except Exception:
            print("--- [WARNING] Redis unavailable. Falling back to LOCAL In-Memory Store. (History will clear on server restart) ---")

    def save_message(self, session_id: str, role: str, content: str):
        entry = {"role": role, "content": content}
        if self.use_redis:
            self.redis.rpush(f"chat:{session_id}", json.dumps(entry))
            self.redis.expire(f"chat:{session_id}", 86400) # 24h expiration
        else:
            if session_id not in self.local_cache:
                self.local_cache[session_id] = []
            self.local_cache[session_id].append(entry)
            # Limit local memory
            if len(self.local_cache[session_id]) > 50:
                self.local_cache[session_id].pop(0)

    def get_context(self, session_id: str, limit: int = 5) -> List[Dict]:
        if self.use_redis:
            messages = self.redis.lrange(f"chat:{session_id}", -limit, -1)
            return [json.loads(m) for m in messages] if messages else []
        else:
            return self.local_cache.get(session_id, [])[-limit:]

    def clear(self, session_id: str):
        if self.use_redis:
            self.redis.delete(f"chat:{session_id}")
        else:
            if session_id in self.local_cache:
                del self.local_cache[session_id]

memory_service = MemoryService()
