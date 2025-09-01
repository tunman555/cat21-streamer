import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.manager import ConnectionManager

app = FastAPI(title="CAT21 Stream Server")
manager = ConnectionManager()

app.mount("/public", StaticFiles(directory="public"), name="public")

@app.get("/")
def root():
    return RedirectResponse(url="/public/index.html")

@app.get("/health")
def health():
    return {"ok": True}

# ✅ stream: just keep the connection open; no receiving required
@app.websocket("/ws/stream")
async def ws_stream(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await asyncio.sleep(3600)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ✅ ingest: receive text and broadcast it
@app.websocket("/ws/ingest")
async def ws_ingest(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            msg = await websocket.receive_text()
            print(f"[ingest] got {len(msg)} bytes")
            await manager.broadcast_text(msg)
    except WebSocketDisconnect:
        pass

# 🔧 quick debug: send 10 test messages to all /ws/stream clients
@app.get("/debug/ping")
async def debug_ping():
    async def _spam():
        for i in range(10):
            await manager.broadcast_text(f'{{"debug": true, "seq": {i}}}')
            await asyncio.sleep(0.2)
    asyncio.create_task(_spam())
    return {"started": True}
