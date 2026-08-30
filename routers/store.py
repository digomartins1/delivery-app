from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.store import StoreStatusSchema
from core.security import get_current_user
from core.websocket import manager

router = APIRouter(tags=["Store"])

@router.get("/api/store-status/{store_id}")
def get_store_status(store_id: int, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.store_id == store_id).first()
    return {"is_open": u.is_open if u else False}

@router.post("/api/store-status/{store_id}")
async def toggle_store_status(
    store_id: int,
    data: StoreStatusSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.store_id != store_id:
        raise HTTPException(status_code=403, detail="Ação não autorizada")
    current_user.is_open = data.is_open
    db.commit()
    await manager.broadcast(store_id, {"type": "store_status", "is_open": current_user.is_open})
    return {"status": "ok", "is_open": current_user.is_open}

@router.websocket("/ws/{store_id}")
async def websocket_endpoint(ws: WebSocket, store_id: int):
    await manager.connect(ws, store_id)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ws, store_id)