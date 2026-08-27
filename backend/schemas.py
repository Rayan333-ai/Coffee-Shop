
from pydantic import BaseModel
from typing import List, Optional


class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int


class OrderCreate(BaseModel):
    customer_id: int
    items: List[OrderItemCreate]