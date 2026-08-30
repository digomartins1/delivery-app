from typing import List, Optional
from pydantic import BaseModel

class OrderItemSchema(BaseModel):
    product_id: Optional[int] = None
    name: Optional[str] = None
    price: Optional[float] = None
    quantity: int = 1
    obs: Optional[str] = ""

class OrderCreateSchema(BaseModel):
    cliente: str
    phone: str
    tipo_entrega: str = "Entrega"
    endereco: Optional[str] = ""
    pagamento: str = "Pix"
    troco: Optional[str] = ""
    observacao: Optional[str] = ""
    items: List[OrderItemSchema]

class StatusUpdateSchema(BaseModel):
    status: str