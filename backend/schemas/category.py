from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CategoryCreate(BaseModel):
    name: str
    icon: Optional[str] = None
    category_type: str = "expense"  # expense | income
    color: Optional[str] = None


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    category_type: Optional[str] = None
    color: Optional[str] = None


class CategoryResponse(BaseModel):
    id: int
    user_id: int
    name: str
    icon: Optional[str] = None
    category_type: str
    is_default: bool
    color: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
