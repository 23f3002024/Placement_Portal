import json
import redis
from functools import wraps
from flask import current_app, request

_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None:
        url = current_app.config.get("REDIS_URL", "redis://localhost:6379/0")
        _redis_client = redis.from_url(url, decode_responses=True)
    return _redis_client


def cache_response(timeout=300, key_prefix="cache"):
    """
    Decorator to cache a route's JSON response in Redis.
    timeout in seconds, default 5 minutes.
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            r = get_redis()
            cache_key = f"{key_prefix}:{fn.__name__}:{request.full_path}"

            try:
                cached = r.get(cache_key)
                if cached:
                    return json.loads(cached), 200
            except Exception:
                pass  # if redis is down, just run normally

            response = fn(*args, **kwargs)

            # response might be a tuple (data, status) or just a response object
            try:
                if isinstance(response, tuple):
                    data, status = response
                    r.setex(cache_key, timeout, json.dumps(data.get_json()))
                else:
                    r.setex(cache_key, timeout, json.dumps(response.get_json()))
            except Exception:
                pass

            return response
        return wrapper
    return decorator


def invalidate_cache(pattern):
    r = get_redis()
    try:
        keys = r.keys(f"cache:*{pattern}*")
        if keys:
            r.delete(*keys)
    except Exception as e:
        print(f"Cache invalidation failed: {e}")


def set_cache(key, value, timeout=300):
    r = get_redis()
    try:
        r.setex(key, timeout, json.dumps(value))
    except Exception as e:
        print(f"Cache set failed: {e}")


def get_cache(key):
    r = get_redis()
    try:
        val = r.get(key)
        return json.loads(val) if val else None
    except Exception:
        return None