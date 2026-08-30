import math
from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.customer import Customer, LoyaltyRedemption
from models.order import Order
from models.user import User
from schemas.loyalty import RedeemSchema
from core.security import get_current_user, get_utc_now, get_date_range_utc
from core.websocket import manager

router = APIRouter(prefix="/api", tags=["Loyalty"])

@router.get("/loyalty/{store_id}/{phone}")
def get_customer_loyalty(store_id: int, phone: str, db: Session = Depends(get_db)):
    c = db.query(Customer).filter(Customer.phone == phone, Customer.store_id == store_id).first()
    redemptions = db.query(LoyaltyRedemption).filter(
        LoyaltyRedemption.phone == phone,
        LoyaltyRedemption.store_id == store_id
    ).order_by(LoyaltyRedemption.id.desc()).all()

    redemptions_data = [{
        "id": r.id,
        "name": r.name,
        "endereco": r.endereco,
        "tipo_entrega": r.tipo_entrega,
        "data": (r.redeemed_at - timedelta(hours=3)).strftime("%d/%m/%Y às %H:%M") if r.redeemed_at else ""
    } for r in redemptions]

    return {
        "stamps": c.stamps if c else 0,
        "name": c.name if c else "",
        "redemptions": redemptions_data
    }

@router.post("/loyalty/redeem/{store_id}")
async def redeem_loyalty(store_id: int, data: RedeemSchema, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.store_id == store_id).first()
    if not u or not u.is_open:
        raise HTTPException(status_code=403, detail="A loja está fechada no momento")

    c = db.query(Customer).filter(Customer.phone == data.phone, Customer.store_id == store_id).first()
    if not c or c.stamps < 10:
        raise HTTPException(status_code=400, detail="Você ainda não tem 10 carimbos para resgatar.")

    c.stamps -= 10
    now = get_utc_now()

    redemption = LoyaltyRedemption(
        phone=data.phone,
        name=data.name,
        store_id=store_id,
        endereco=data.endereco if data.tipo_entrega == "Entrega" else "Retirada no Balcão",
        tipo_entrega=data.tipo_entrega,
        redeemed_at=now
    )
    db.add(redemption)

    order = Order(
        cliente=data.name,
        phone=data.phone,
        itens="🎁 1x LANCHE GRÁTIS (PRÊMIO FIDELIDADE 10 PEDIDOS)",
        total=0.0,
        tipo_entrega=data.tipo_entrega,
        endereco=data.endereco if data.tipo_entrega == "Entrega" else "Retirada no Balcão",
        pagamento="Grátis (Fidelidade)",
        troco="",
        observacao="Resgate de Cartão Fidelidade",
        store_id=store_id,
        created_at=now
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    db.refresh(redemption)

    data_formatada = (redemption.redeemed_at - timedelta(hours=3)).strftime("%d/%m/%Y às %H:%M")

    await manager.broadcast(store_id, {
        "id": int(order.id),
        "cliente": order.cliente,
        "phone": order.phone,
        "total": "0.00",
        "itens": order.itens,
        "tipo_entrega": order.tipo_entrega,
        "endereco": order.endereco,
        "pagamento": order.pagamento,
        "troco": "",
        "observacao": order.observacao,
        "status": "Pendente",
        "is_reward": True,
        "redeemed_at": data_formatada
    })

    return {
        "status": "ok",
        "order_id": int(order.id),
        "redeemed_at": data_formatada,
        "endereco": order.endereco,
        "tipo_entrega": order.tipo_entrega
    }

@router.get("/loyalty-admin/{store_id}")
def get_loyalty_admin(
    store_id: int,
    nome: Optional[str] = None,
    data_filtro: Optional[str] = None,
    page: int = 1,
    limit: int = 5,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.store_id != store_id:
        raise HTTPException(status_code=403, detail="Acesso negado")

    ready_query = db.query(Customer).filter(Customer.store_id == store_id, Customer.stamps >= 10)
    if nome:
        ready_query = ready_query.filter(Customer.name.ilike(f"%{nome}%"))
    ready_customers = ready_query.all()
    ready_list = [{"id": c.id, "name": c.name, "phone": c.phone, "stamps": c.stamps} for c in ready_customers]

    query = db.query(LoyaltyRedemption).filter(LoyaltyRedemption.store_id == store_id)
    if nome:
        query = query.filter(LoyaltyRedemption.name.ilike(f"%{nome}%"))
    if data_filtro:
        start_utc, end_utc = get_date_range_utc(data_filtro)
        if start_utc and end_utc:
            query = query.filter(LoyaltyRedemption.redeemed_at >= start_utc, LoyaltyRedemption.redeemed_at <= end_utc)

    total_count = query.count()
    total_pages = max(1, math.ceil(total_count / limit))
    offset = (page - 1) * limit
    redemptions = query.order_by(LoyaltyRedemption.id.desc()).offset(offset).limit(limit).all()

    redemptions_list = [{
        "id": r.id,
        "name": r.name,
        "phone": r.phone,
        "endereco": r.endereco,
        "tipo_entrega": r.tipo_entrega,
        "data": (r.redeemed_at - timedelta(hours=3)).strftime("%d/%m/%Y às %H:%M") if r.redeemed_at else ""
    } for r in redemptions]

    return {
        "ready": ready_list,
        "redemptions": redemptions_list,
        "total": total_count,
        "page": page,
        "pages": total_pages
    }