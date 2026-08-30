from pydantic import BaseModel

class StoreStatusSchema(BaseModel):
    is_open: bool