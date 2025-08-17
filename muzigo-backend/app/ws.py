from fastapi import WebSocket
from typing import Dict
import asyncio
from redis.asyncio import Redis
from app.config import settings

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: str):
        self.active_connections.pop(user_id, None)

    async def broadcast(self, message: str):
        for user_id, ws in list(self.active_connections.items()):
            try:
                await ws.send_text(message)
            except Exception:
                self.disconnect(user_id)

manager = ConnectionManager()

async def redis_listener():
    redis: Redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    pubsub = redis.pubsub()
    await pubsub.subscribe("jobs:broadcast")
    try:
        while True:
            msg = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if msg and (data := msg.get("data")):
                await manager.broadcast(str(data))
            await asyncio.sleep(0.05)
    finally:
        await pubsub.close()
        await redis.close()
