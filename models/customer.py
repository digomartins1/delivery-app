from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime
from database import Base

def utc_now():
    return datetime.now(timezone.utc)

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, index=True, nullable=False)
    name = Column(String, nullable=False)
    stamps = Column(Integer, default=0)
    store_id = Column(Integer, index=True, default=1)

class LoyaltyRedemption(Base):
    __tablename__ = "loyalty_redemptions"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, index=True, nullable=False)
    name = Column(String, nullable=False)
    store_id = Column(Integer, index=True, default=1)
    endereco = Column(Text, nullable=True)
    tipo_entrega = Column(String, default="Entrega")
    redeemed_at = Column(DateTime(timezone=True), default=utc_now)