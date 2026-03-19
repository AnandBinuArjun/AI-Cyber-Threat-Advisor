import hashlib
import json
import time
from typing import Optional, Any

class CacheService:
    def __init__(self):
        self.redis_client = None
        self._memory_cache = {} # Fallback if Redis is offline
        self._setup_redis()

    def _setup_redis(self):
        try:
            import redis
            # 💡 Add timeout to prevent startup hang if Redis is missing
            self.redis_client = redis.Redis(host="localhost", port=6379, decode_responses=True, socket_timeout=1)
            self.redis_client.ping()
            print("--- [CACHE] Redis Connected Successfully ---")
        except Exception:
            print("--- [CACHE] Redis Offline. Using In-Memory Fallback. ---")
            self.redis_client = None

    def _generate_key(self, text: str, mode: str) -> str:
        raw = f"{mode}:{text.strip().lower()}"
        return hashlib.md5(raw.encode()).hexdigest()

    def get(self, text: str, mode: str) -> Optional[Any]:
        key = self._generate_key(text, mode)
        
        # 1. Try Redis
        if self.redis_client:
            try:
                data = self.redis_client.get(key)
                if data: return json.loads(data)
            except Exception: pass
            
        # 2. Try Memory
        cached = self._memory_cache.get(key)
        if cached and cached["expiry"] > time.time():
            return cached["value"]
            
        return None

    def set(self, text: str, mode: str, value: Any, ttl: int = 3600):
        key = self._generate_key(text, mode)
        
        # 1. Set Redis
        if self.redis_client:
            try:
                self.redis_client.setex(key, ttl, json.dumps(value))
                return
            except Exception: pass
            
        # 2. Set Memory
        self._memory_cache[key] = {
            "value": value,
            "expiry": time.time() + ttl
        }

cache_service = CacheService()
