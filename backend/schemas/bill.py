from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BillCreate(BaseModel):
    name: str
    amount: float
    due_day: int  # 1-28
    frequency: str = "monthly"
    category_id: Optional[int] = None
    auto_remind_days_before: int = 3


class BillUpdate(BaseModel):
    name: Optional[str] = None
    amount: Optional[float] = None
    due_day: Optional[int] = None
    frequency: Optional[str] = None
    category_id: Optional[int] = None
    auto_remind_days_before: Optional[int] = None
    is_active: Optional[bool] = None


class BillResponse(BaseModel):
    id: int
    user_id: int
    name: str
    amount: float
    due_day: int
    frequency: str
    category_id: Optional[int] = None
    auto_remind_days_before: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UpcomingBill(BaseModel):
    id: int
    name: str
    amount: float
    due_date: str
    days_until_due: int
    status: str  # upcoming | due_today | overdue
