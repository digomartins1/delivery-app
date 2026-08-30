from sqlalchemy import Column, Integer, String, Float, Text
from database import Base

class PizzaFlavor(Base):
    __tablename__ = "pizza_flavors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    ingredients = Column(Text, nullable=True)
    image_url = Column(String, nullable=True)
    store_id = Column(Integer, index=True, default=1)

class PizzaSize(Base):
    __tablename__ = "pizza_sizes"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    slices = Column(String, nullable=False)
    base_multiplier = Column(Float, default=1.0)
    store_id = Column(Integer, index=True, default=1)

class PizzaCrust(Base):
    __tablename__ = "pizza_crusts"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    price = Column(Float, default=0.0)
    store_id = Column(Integer, index=True, default=1)

class Addon(Base):
    __tablename__ = "addons"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    image_url = Column(String, nullable=True)
    store_id = Column(Integer, index=True, default=1)