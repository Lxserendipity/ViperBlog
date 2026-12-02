import json
from hashlib import sha256

import redis

import config
from models.database.feed_revision import get_feed_revision

_redis = redis.Redis.from_url(
    config.REDIS_URL, decode_responses=True, socket_connect_timeout=0.3, socket_timeout=0.3,
    retry_on_timeout=False,
) if config.REDIS_URL else None


def read_feed(feed, user_uuid, query, page, limit, load):
    if _redis is None:
        return load()
    revision = get_feed_revision()
    dimensions = [config.MYSQL_HOST, config.MYSQL_PORT, config.MYSQL_DATABASE,
                  revision, feed, user_uuid, query, page, limit]
    digest = sha256(json.dumps(dimensions, ensure_ascii=False).encode()).hexdigest()
    key = f'lxsbbs:feed:v3:{digest}'
    try:
        cached = _redis.get(key)
        if cached is not None:
            return json.loads(cached)
    except (redis.RedisError, ValueError):
        return load()
    result = load()
    try:
        _redis.setex(key, config.FEED_CACHE_TTL, json.dumps(result, ensure_ascii=False))
    except redis.RedisError:
        pass
    return result
