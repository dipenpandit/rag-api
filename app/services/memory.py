from redis.asyncio import Redis
from typing import List, Dict
import json

redis = Redis.from_url("redis://redis:6379/0", decode_responses=True)

HISTORY_KEY = "chat:history:{session_id}"

async def get_history(session_id: str) -> List[Dict[str, str]]:
    raw = await redis.get(HISTORY_KEY.format(session_id=session_id))
    return json.loads(raw) if raw else []

async def append_message(session_id: str, role: str, content: str):
    history = await get_history(session_id)
    history.append({"role": role, "content": content})
    await redis.set(HISTORY_KEY.format(session_id=session_id), json.dumps(history))