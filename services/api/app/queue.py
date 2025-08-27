import json, os
from redis import Redis

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
r = Redis.from_url(REDIS_URL, decode_responses=True)
QUEUE_KEY = "queue:gen"

def enqueue(job_id: str):
    r.rpush(QUEUE_KEY, job_id)

def set_hash(key: str, mapping: dict):
    encoded = {k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in mapping.items()}
    r.hset(key, mapping=encoded)

def get_hash(key: str) -> dict:
    data = r.hgetall(key)
    if not data:
        return {}
    def decode(v):
        try:
            return json.loads(v)
        except Exception:
            return v
    return {k: decode(v) for k, v in data.items()}

# expose redis for other modules
REDIS = r
