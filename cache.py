"""Tiny Redis cache. If REDIS_URL isn't set or Redis is down, it just skips caching."""
import json
import os
import redis

TTL_SECONDS = 600   # prices go stale; 10 minutes is a fair trade-off

_url = os.getenv("REDIS_URL")
_client = redis.Redis.from_url(_url, decode_responses=True) if _url else None


def cached(key, compute, ttl=TTL_SECONDS):
    """Return (value, hit). Looks in Redis first; on a miss runs compute() and stores it."""
    if _client:
        try:
            raw = _client.get(key)
            if raw is not None:
                return json.loads(raw), True
        except redis.RedisError:
            pass                       # Redis down -> behave like no cache

    value = compute()

    if _client:
        try:
            _client.set(key, json.dumps(value), ex=ttl)
        except redis.RedisError:
            pass
    return value, False
