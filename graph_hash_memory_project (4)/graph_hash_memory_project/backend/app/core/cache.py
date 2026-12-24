from typing import Optional, Any
import hashlib

class HashCache:
    def __init__(self, max_size=1000):
        self.cache = {}
        self.stats = {"hits": 0, "misses": 0}
        self.max_size = max_size
        self.history = []  # Store last 20 hit rates

    def _hash_key(self, key: str) -> str:
        return hashlib.sha256(key.encode()).hexdigest()

    def _update_history(self):
        total = self.stats["hits"] + self.stats["misses"]
        rate = (self.stats["hits"] / total * 100) if total > 0 else 0
        self.history.append(rate)
        if len(self.history) > 20:
            self.history.pop(0)

    def get(self, key: str) -> Optional[Any]:
        h_key = self._hash_key(key)
        if h_key in self.cache:
            self.stats["hits"] += 1
            self._update_history()
            return self.cache[h_key]
        self.stats["misses"] += 1
        self._update_history()
        return None

    def set(self, key: str, value: Any):
        h_key = self._hash_key(key)
        if len(self.cache) >= self.max_size:
            # Simple FIFO removal
            self.cache.pop(next(iter(self.cache)))
        self.cache[h_key] = value

    def clear(self):
        self.cache = {}
        self.stats = {"hits": 0, "misses": 0}
        self.history = []

    def get_stats(self):
        total = self.stats["hits"] + self.stats["misses"]
        hit_rate = (self.stats["hits"] / total * 100) if total > 0 else 0
        return {
            "hits": self.stats["hits"],
            "misses": self.stats["misses"],
            "total_queries": total,
            "hit_rate": hit_rate,
            "cache_size": len(self.cache),
            "history": self.history
        }

query_cache = HashCache()
