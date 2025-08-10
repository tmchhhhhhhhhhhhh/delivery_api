from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import timedelta


class SignUpSchema(BaseModel):
    id: Optional[int]
    username: str
    password: str
    email: EmailStr
    is_active: bool = False
    is_superuser: bool = False

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "username": "john_pork",
                "password": "securepassword123",
                "email": "johnpork228@gmail.com",
                "is_active": False,
                "is_superuser": False
            }
        }

class LoginSchema(BaseModel):
    username: str
    password: str

    class Config:
        orm_mode = True

class Settings(BaseModel):
    authjwt_secret_key:str = "ipeungpiengrtefytui76sa67fs6a6a7a6ssa76sagx7asx"
    authjwt_access_token_expires: timedelta = timedelta(minutes=15)  
    authjwt_refresh_token_expires: timedelta = timedelta(days=30) 

class OrderSchema(BaseModel):
    id: Optional[int]
    user_id: Optional[int]
    status: Optional[str] = "pending"
    quantity: int 
    price: int
    pizza_size: Optional[str] = "medium"
    pizza_type: Optional[str] = "pepperoni"

    @validator("pizza_size", pre=True, always=True)
    def pizza_size_to_str(cls, v):
        if v is None:
            return v
        return str(v)

    @validator("pizza_type", pre=True, always=True)
    def pizza_type_to_str(cls, v):
        if v is None:
            return v
        return str(v)

    @validator("status", pre=True, always=True)
    def status_to_str(cls, v):
        if v is None:
            return v
        return str(v)

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "user_id": 1,
                "quantity": "1",
                "price": 1200,
                "pizza_size": "medium",
                "pizza_type": "pepperoni"
            }
        }

class OrderStatusSchema(BaseModel):
    status: Optional[str] = "pending"

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "status": "delivered"
            }
        }