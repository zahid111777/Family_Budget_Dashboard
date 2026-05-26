from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class TransactionCreate(BaseModel):
    category_id: Optional[int] = None
    transaction_type: str  # income | expense
    amount: float
    description: Optional[str] = None
    transaction_date: date
    payment_method: Optional[str] = None
    is_recurring: bool = False
    tags: Optional[str] = None


class TransactionUpdate(BaseModel):
    category_id: Optional[int] = None
    transaction_type: Optional[str] = None
    amount: Optional[float] = None
    description: Optional[str] = None
    transaction_date: Optional[date] = None
    payment_method: Optional[str] = None
    is_recurring: Optional[bool] = None
    tags: Optional[str] = None


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    transaction_type: str
    amount: float
    description: Optional[str] = None
    transaction_date: date
    payment_method: Optional[str] = None
    is_recurring: bool
    tags: Optional[str] = None
    source: str
    created_at: datetime

    class Config:
        from_attributes = True


class TransactionFilter(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    category_id: Optional[int] = None
    transaction_type: Optional[str] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
