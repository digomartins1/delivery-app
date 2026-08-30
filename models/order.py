from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from database import Base

def utc_now():
    return datetime.now(timezone.utc)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    cliente = Column(String, nullable=False)
    phone = Column(String, nullable=True, index=True)
    itens = Column(Text, nullable=False)
    total = Column(Float, nullable=False)
    tipo_entrega = Column(String, default="Entrega")
    endereco = Column(Text, nullable=True)
    pagamento = Column(String, default="Pix")
    troco = Column(String, nullable=True)
    observacao = Column(Text, nullable=True)
    status = Column(String, default="Pendente")
    store_id = Column(Integer, index=True, default=1)
    created_at = Column(DateTime(timezone=True), default=utc_now)