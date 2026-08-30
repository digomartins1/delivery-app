from typing import Optional
from pydantic import BaseModel

class ProductSchema(BaseModel):
    name: str
    price: float
    category: str
    description: Optional[str] = ""
    image_url: Optional[str] = ""