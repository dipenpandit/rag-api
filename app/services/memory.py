from langgraph.checkpoint.redis import RedisSaver  
from app.config import settings

DB_URI = f"redis://{settings.redis_host}:{settings.redis_port}"

checkpointer = None
def get_checkpointer() -> RedisSaver:
    global checkpointer
    with RedisSaver.from_conn_string(DB_URI) as checkpointer:
        checkpointer.setup()
        checkpointer = checkpointer
    return checkpointer
