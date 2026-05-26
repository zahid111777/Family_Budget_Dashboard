from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BudgetCreate(BaseModel):
    category_id: int
    month: int
    year: int
    budgeted_amount: float


class BudgetUpdate(BaseModel):
    budgeted_amount: Optional[float] = None


class BudgetResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    category_name: Optional[str] = None
    month: int
    year: int
    budgeted_amount: float
    actual_amount: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class BudgetVsActual(BaseModel):
    category_id: int
    category_name: str
    budgeted_amount: float
    actual_amount: float
    percentage: float
    status: str
