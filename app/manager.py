from typing import Set
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self) -> None:
        self.active: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.add(websocket)
        print(f"[manager] connected. clients={len(self.active)}")

    def disconnect(self, websocket: WebSocket):
        self.active.discard(websocket)
        print(f"[manager] disconnected. clients={len(self.active)}")

    async def broadcast_text(self, message: str):
        dead = []
        for ws in list(self.active):
            try:
                await ws.send_text(message)
            except Exception as e:
                print(f"[manager] send error: {e}")
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)
        if self.active:
            print(f"[manager] broadcasted to {len(self.active)} client(s)")