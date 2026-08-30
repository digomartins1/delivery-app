from typing import Optional
from pydantic import BaseModel

class RedeemSchema(BaseModel):
    phone: str
    name: str
    tipo_entrega: str = "Entrega"
    endereco: Optional[str] = ""