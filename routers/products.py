import os
import uuid
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from database import get_db
from models.product import Product
from models.user import User
from schemas.product import ProductSchema
from core.security import get_current_user
from core.config import ALLOWED_IMAGE_EXTENSIONS, UPLOAD_DIR

router = APIRouter(prefix="/api", tags=["Products"])

@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Formato de imagem não permitido. Use PNG, JPG ou WEBP.")

    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"image_url": f"/static/uploads/{filename}"}

@router.get("/products/{store_id}")
def list_products(store_id: int, nome: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Product).filter(Product.store_id == store_id)
    if nome:
        query = query.filter(Product.name.ilike(f"%{nome}%"))
    return query.all()

@router.post("/products/{store_id}")
def add_product(
    store_id: int,
    data: ProductSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.store_id != store_id:
        raise HTTPException(status_code=403, detail="Ação não autorizada")
    p = Product(**data.model_dump(), store_id=store_id)
    db.add(p)
    db.commit()
    return {"status": "ok"}

@router.put("/products/{product_id}")
def update_product(
    product_id: int,
    data: ProductSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    p = db.query(Product).filter(Product.id == product_id, Product.store_id == current_user.store_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    for k, v in data.model_dump().items():
        setattr(p, k, v)
    db.commit()
    return {"status": "ok"}

@router.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    p = db.query(Product).filter(Product.id == product_id, Product.store_id == current_user.store_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    db.delete(p)
    db.commit()
    return {"status": "ok"}