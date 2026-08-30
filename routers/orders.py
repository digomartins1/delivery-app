import math
from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.order import Order
from models.product import Product
from models.pizza import Addon
from models.customer import Customer
from models.user import User
from schemas.order import OrderCreateSchema, StatusUpdateSchema
from core.security import get_current_user, get_date_range_utc, get_utc_now
from core.websocket import manager

router = APIRouter(tags=["Orders"])


@router.post("/order/{store_id}")
async def create_order(store_id: int, data: OrderCreateSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.store_id == store_id).first()
    if not user or not user.is_open:
        raise HTTPException(status_code=403, detail="A loja está fechada no momento")

    if not data.items:
        raise HTTPException(status_code=400, detail="O carrinho está vazio")

    calculated_total = 0.0
    summary_items = []

    for item in data.items:
        qty = max(1, item.quantity)

        if item.product_id:
            product = db.query(Product).filter(Product.id == item.product_id, Product.store_id == store_id).first()
            if not product:
                addon = db.query(Addon).filter(Addon.id == item.product_id, Addon.store_id == store_id).first()
                if addon:
                    unit_price = addon.price
                    item_name = addon.name
                else:
                    unit_price = float(item.price or 0.0)
                    item_name = item.name or "Item Especial"
            else:
                unit_price = product.price
                item_name = product.name
        else:
            unit_price = float(item.price or 0.0)
            item_name = item.name or "Pizza Especial"

        calculated_total += unit_price * qty
        item_text = f"{qty}x {item_name}"
        if item.obs:
            item_text += f" ({item.obs})"
        summary_items.append(item_text)

    order = Order(
        cliente=data.cliente,
        phone=data.phone,
        itens=" | ".join(summary_items),
        total=round(calculated_total, 2),
        tipo_entrega=data.tipo_entrega,
        endereco=data.endereco if data.tipo_entrega == "Entrega" else "Retirada no Balcão",
        pagamento=data.pagamento,
        troco=data.troco,
        observacao=data.observacao,
        store_id=store_id,
        created_at=get_utc_now()
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    await manager.broadcast(store_id, {
        "id": int(order.id),
        "cliente": order.cliente,
        "phone": order.phone,
        "total": f"{order.total:.2f}",
        "itens": order.itens,
        "tipo_entrega": order.tipo_entrega,
        "endereco": order.endereco,
        "pagamento": order.pagamento,
        "troco": order.troco,
        "observacao": order.observacao,
        "status": "Pendente"
    })

    return {
        "order_id": int(order.id),
        "total": order.total,
        "resumo": order.itens,
        "tipo_entrega": order.tipo_entrega,
        "endereco": order.endereco,
        "pagamento": order.pagamento,
        "troco": order.troco
    }


@router.get("/api/order-status/{order_id}")
def get_order_status(order_id: int, db: Session = Depends(get_db)):
    o = db.query(Order).filter(Order.id == order_id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return {"status": o.status, "cliente": o.cliente, "total": o.total}


@router.get("/api/customer/orders/{store_id}/{phone}")
def get_customer_orders(
        store_id: int,
        phone: str,
        data_filtro: Optional[str] = None,
        page: int = 1,
        limit: int = 5,
        db: Session = Depends(get_db)
):
    query = db.query(Order).filter(Order.phone == phone, Order.store_id == store_id)
    if data_filtro:
        start_utc, end_utc = get_date_range_utc(data_filtro)
        if start_utc and end_utc:
            query = query.filter(Order.created_at >= start_utc, Order.created_at <= end_utc)

    total_count = query.count()
    total_pages = max(1, math.ceil(total_count / limit))
    offset = (page - 1) * limit
    orders = query.order_by(Order.id.desc()).offset(offset).limit(limit).all()

    items = [{
        "id": o.id,
        "itens": o.itens,
        "total": o.total,
        "status": o.status,
        "tipo_entrega": o.tipo_entrega,
        "endereco": o.endereco,
        "pagamento": o.pagamento,
        "data": (o.created_at - timedelta(hours=3)).strftime("%d/%m/%Y às %H:%M") if o.created_at else ""
    } for o in orders]

    return {"items": items, "total": total_count, "page": page, "pages": total_pages}


@router.get("/api/orders/{store_id}")
def list_pending_orders(
        store_id: int,
        page: int = 1,
        limit: int = 6,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user.store_id != store_id:
        raise HTTPException(status_code=403, detail="Acesso negado")

    query = db.query(Order).filter(Order.store_id == store_id, Order.status != "Concluído")
    total_count = query.count()
    total_pages = max(1, math.ceil(total_count / limit))
    offset = (page - 1) * limit
    orders = query.order_by(Order.id.desc()).offset(offset).limit(limit).all()

    return {"items": orders, "total": total_count, "page": page, "pages": total_pages}


@router.get("/api/history/{store_id}")
def get_order_history(
        store_id: int,
        nome: Optional[str] = None,
        data_filtro: Optional[str] = None,
        page: int = 1,
        limit: int = 6,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user.store_id != store_id:
        raise HTTPException(status_code=403, detail="Acesso negado")

    query = db.query(Order).filter(Order.store_id == store_id)
    if nome:
        query = query.filter(Order.cliente.ilike(f"%{nome}%"))
    if data_filtro:
        start_utc, end_utc = get_date_range_utc(data_filtro)
        if start_utc and end_utc:
            query = query.filter(Order.created_at >= start_utc, Order.created_at <= end_utc)
    else:
        lim = get_utc_now() - timedelta(days=30)
        query = query.filter(Order.created_at >= lim)

    total_count = query.count()
    total_pages = max(1, math.ceil(total_count / limit))
    offset = (page - 1) * limit
    orders = query.order_by(Order.id.desc()).offset(offset).limit(limit).all()

    items = [{
        "id": o.id,
        "cliente": o.cliente,
        "phone": o.phone,
        "itens": o.itens,
        "total": o.total,
        "tipo_entrega": o.tipo_entrega,
        "endereco": o.endereco,
        "pagamento": o.pagamento,
        "troco": o.troco,
        "observacao": o.observacao,
        "status": "Pendente",
        "data": (o.created_at - timedelta(hours=3)).strftime("%d/%m/%Y às %H:%M") if o.created_at else ""
    } for o in orders]

    return {"items": items, "total": total_count, "page": page, "pages": total_pages}


@router.post("/api/orders/{order_id}/status")
async def update_order_status(
        order_id: int,
        data: StatusUpdateSchema,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    o = db.query(Order).filter(Order.id == order_id, Order.store_id == current_user.store_id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    o.status = data.status
    if o.status == "Concluído" and o.phone and o.total > 0:
        c = db.query(Customer).filter(Customer.phone == o.phone, Customer.store_id == o.store_id).first()
        if not c:
            c = Customer(phone=o.phone, name=o.cliente, store_id=o.store_id, stamps=1)
            db.add(c)
        else:
            c.stamps += 1

        db.commit()
        if c.stamps == 10:
            await manager.broadcast(o.store_id, {
                "type": "loyalty_milestone",
                "cliente": c.name,
                "phone": c.phone,
                "stamps": c.stamps
            })

    db.commit()
    await manager.broadcast(o.store_id, {"id": int(o.id), "status": o.status})
    return {"status": "ok"}