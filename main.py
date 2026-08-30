import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from database import engine, Base, SessionLocal
from core.config import UPLOAD_DIR
from core.security import get_password_hash
from models.user import User
from models.product import Product
from models.pizza import PizzaFlavor, PizzaCrust, Addon

from routers import (
    auth_router,
    products_router,
    orders_router,
    loyalty_router,
    store_router,
    catalog_router
)

os.makedirs(UPLOAD_DIR, exist_ok=True)

def seed_initial_data(db: Session):
    if not db.query(User).filter(User.username == "admin").first():
        hashed = get_password_hash("123456")
        db.add(User(username="admin", password=hashed, store_id=1, is_open=True))

    if db.query(Product).count() == 0:
        db.add_all([
            Product(name="X-Salada Especial", price=24.00, store_id=1, category="Lanches", description="Pão artesanal, hambúrguer 160g, queijo, alface, tomate e maionese da casa.", image_url="https://images.unsplash.com/photo-1568901346375-23c9450c58cd?q=80&w=300"),
            Product(name="X-Bacon Crocante", price=28.50, store_id=1, category="Lanches", description="Hambúrguer suculento, generosas fatias de bacon e cheddar cremoso.", image_url="https://images.unsplash.com/photo-1553979459-d2229ba7433b?q=80&w=300"),
            Product(name="Dogão Tradicional", price=18.00, store_id=1, category="Cachorro Quente", description="Duas salsichas, molho especial, milho, batata palha e queijo.", image_url="https://images.unsplash.com/photo-1619740455993-9e612b1af08a?q=80&w=300"),
            Product(name="Batata Frita com Cheddar e Bacon", price=32.00, store_id=1, category="Porções", description="500g de batata crocante coberta com cheddar derretido e bacon.", image_url="https://images.unsplash.com/photo-1573080496219-bb080dd4f877?q=80&w=300")
        ])

    if db.query(PizzaFlavor).count() == 0:
        db.add_all([
            PizzaFlavor(name="Picanha do Chef", price=90.00, ingredients="Alho Poró, Cream Cheese, Molho, Orégano, Parmesão, Picanha, Queijo Mussarela", image_url="https://images.unsplash.com/photo-1513104890138-7c749659a591?q=80&w=300", store_id=1),
            PizzaFlavor(name="Lombo com Abacaxi", price=90.00, ingredients="Abacaxi, Lombo, Molho, Orégano, Queijo Mussarela", image_url="https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?q=80&w=300", store_id=1),
            PizzaFlavor(name="Costela 4 Queijos", price=90.00, ingredients="Catupiry, Costela Desfiada, Molho, Orégano, Provolone, Queijo Mussarela, Queijo Prato", image_url="https://images.unsplash.com/photo-1593560708920-61dd98c46a4e?q=80&w=300", store_id=1),
            PizzaFlavor(name="4 Queijos com Palmito", price=90.00, ingredients="Catupiry, Molho de Tomate, Orégano, Palmito, Parmesão, Provolone, Queijo Mussarela", image_url="https://images.unsplash.com/photo-1574071318508-1cdbab80d002?q=80&w=300", store_id=1),
            PizzaFlavor(name="Calabria", price=90.00, ingredients="Bacon, Calabresa, Milho, Molho de Tomate, Orégano, Ovo, Queijo Mussarela", image_url="https://images.unsplash.com/photo-1534308983496-4fabb1a015ee?q=80&w=300", store_id=1)
        ])

    if db.query(PizzaCrust).count() == 0:
        db.add_all([
            PizzaCrust(code="catupiry", name="Catupiry", price=0.00, store_id=1),
            PizzaCrust(code="cheddar", name="Cheddar", price=0.00, store_id=1),
            PizzaCrust(code="choc_branco", name="Chocolate Branco", price=8.00, store_id=1),
            PizzaCrust(code="choc_preto", name="Chocolate Preto", price=8.00, store_id=1)
        ])

    if db.query(Addon).count() == 0:
        db.add_all([
            Addon(name="Batata Frita Pequena", price=13.00, description="Porção De Batata Frita Pequena", image_url="https://images.unsplash.com/photo-1573080496219-bb080dd4f877?q=80&w=150", store_id=1),
            Addon(name="Maionese Extra", price=1.00, description="Maionese Extra da Casa", image_url="https://images.unsplash.com/photo-1589301760014-d929f3979dbc?q=80&w=150", store_id=1),
            Addon(name="Coca-Cola 2L", price=16.00, description="Refrigerante Cola 2 Litros", image_url="https://images.unsplash.com/photo-1622483767028-3f66f32aef97?q=80&w=150", store_id=1),
            Addon(name="Polenta Frita Pequena", price=13.00, description="Polenta Frita Pequena Crocante", image_url="https://images.unsplash.com/photo-1541592106381-b31e9677c0e5?q=80&w=150", store_id=1),
            Addon(name="Guaraná Kuat 2L", price=15.00, description="Guaraná KUAT 2L Gelado", image_url="https://images.unsplash.com/photo-1622483767028-3f66f32aef97?q=80&w=150", store_id=1),
            Addon(name="Coca-Cola 600ml", price=9.00, description="Refrigerante Cola 600ml", image_url="https://images.unsplash.com/photo-1622483767028-3f66f32aef97?q=80&w=150", store_id=1)
        ])

    db.commit()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield

app = FastAPI(title="Delivery API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusão dos roteadores
app.include_router(auth_router)
app.include_router(products_router)
app.include_router(orders_router)
app.include_router(loyalty_router)
app.include_router(store_router)
app.include_router(catalog_router)

# Arquivos estáticos (HTMLs, Imagens)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def home():
    return RedirectResponse("/static/index.html")