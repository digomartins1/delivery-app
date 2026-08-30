from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.auth import LoginSchema, TokenResponse
from core.security import verify_password, create_access_token, get_password_hash

router = APIRouter(prefix="/api", tags=["Auth"])

@router.get("/setup")
def setup_admin(db: Session = Depends(get_db)):
    if not db.query(User).filter(User.username == "admin").first():
        hashed = get_password_hash("123456")
        db.add(User(username="admin", password=hashed, store_id=1, is_open=True))
        db.commit()
        return {"msg": "Admin criado com sucesso: admin / 123456"}
    return {"msg": "Setup já realizado"}

@router.post("/login", response_model=TokenResponse)
def login(data: LoginSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos"
        )
    token = create_access_token({"sub": user.username, "store_id": user.store_id})
    return {"access_token": token, "store_id": user.store_id, "username": user.username}