from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class SavingsGoalCreate(BaseModel):
    name: str
    target_amount: float
    current_amount: float = 0.0
    monthly_contribution: Optional[float] = None
    target_date: Optional[date] = None
    priority: str = "medium"


class SavingsGoalUpdate(BaseModel):
    name: Optional[str] = None
    target_amount: Optional[float] = None
    monthly_contribution: Optional[float] = None
    target_date: Optional[date] = None
    priority: Optional[str] = None
    is_active: Optional[bool] = None


class SavingsGoalResponse(BaseModel):
    id: int
    user_id: int
    name: str
    target_amount: float
    current_amount: float
    monthly_contribution: Optional[float] = None
    target_date: Optional[date] = None
    priority: str
    is_active: bool
    progress_percentage: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ContributionRequest(BaseModel):
    amount: float


class SavingsForecast(BaseModel):
    goal_name: str
    remaining: float
    optimistic_months: Optional[float] = None
    realistic_months: Optional[float] = None
    pessimistic_months: Optional[float] = None
    optimistic_date: Optional[str] = None
    realistic_date: Optional[str] = None
    pessimistic_date: Optional[str] = None
    required_monthly: Optional[float] = None
