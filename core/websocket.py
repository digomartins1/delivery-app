from typing import Dict, List
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, ws: WebSocket, store_id: int):
        await ws.accept()
        if store_id not in self.active_connections:
            self.active_connections[store_id] = []
        self.active_connections[store_id].append(ws)

    def disconnect(self, ws: WebSocket, store_id: int):
        if store_id in self.active_connections and ws in self.active_connections[store_id]:
            self.active_connections[store_id].remove(ws)

    async def broadcast(self, store_id: int, data: dict):
        if store_id in self.active_connections:
            for ws in list(self.active_connections[store_id]):
                try:
                    await ws.send_json(data)
                except Exception:
                    self.disconnect(ws, store_id)

manager = ConnectionManager()