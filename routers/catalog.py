from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.pizza import PizzaFlavor, PizzaSize, PizzaCrust, Addon

router = APIRouter(prefix="/api/catalog", tags=["Catalog"])

@router.get("/pizzas/{store_id}")
def get_pizzas(store_id: int, db: Session = Depends(get_db)):
    return db.query(PizzaFlavor).filter(PizzaFlavor.store_id == store_id).all()

@router.get("/sizes/{store_id}")
def get_sizes(store_id: int, db: Session = Depends(get_db)):
    return db.query(PizzaSize).filter(PizzaSize.store_id == store_id).all()

@router.get("/crusts/{store_id}")
def get_crusts(store_id: int, db: Session = Depends(get_db)):
    return db.query(PizzaCrust).filter(PizzaCrust.store_id == store_id).all()

@router.get("/addons/{store_id}")
def get_addons(store_id: int, db: Session = Depends(get_db)):
    return db.query(Addon).filter(Addon.store_id == store_id).all()