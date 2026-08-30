from pydantic import BaseModel

class LoginSchema(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    store_id: int
    username: str