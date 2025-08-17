from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.routes import bids
from app.ws import manager, redis_listener
import asyncio

from app.routes import bids
from app.routes import auth as auth_routes
from app.routes import me as me_routes
from app.routes import kyc as kyc_routes
from app.routes import admin_reviews as admin_reviews_routes

# Optional additional routers
try:
    from app.routes import jobs as jobs_routes
except Exception:
    jobs_routes = None

app = FastAPI(title="Muzigo API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"], allow_credentials=True)

app.include_router(bids.router)
app.include_router(auth_routes.router)
app.include_router(me_routes.router)
app.include_router(kyc_routes.router)
app.include_router(admin_reviews_routes.router)
if jobs_routes:
    app.include_router(jobs_routes.router)

@app.on_event("startup")
async def on_startup():
    asyncio.create_task(redis_listener())

@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket, user_id: str = "anon"):
    await manager.connect(websocket, user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(user_id)

@app.get("/health")
def health():
    return {"status": "ok"}
