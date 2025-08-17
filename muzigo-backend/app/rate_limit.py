from datetime import datetime, timedelta
from redis import Redis
from app.config import settings

redis = Redis.from_url(settings.REDIS_URL)


def allow(key: str, limit: int, window_seconds: int) -> bool:
    now_bucket = int(datetime.utcnow().timestamp()) // window_seconds
    redis_key = f"rl:{key}:{now_bucket}"
    count = redis.incr(redis_key)
    if count == 1:
        redis.expire(redis_key, window_seconds)
    return count <= limit 