import time, uuid

def now_ts() -> int:
    return int(time.time())

def new_id() -> str:
    return str(uuid.uuid4())
