from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.budget import Budget
from models.category import Category
from schemas.budget import BudgetCreate, BudgetUpdate, BudgetResponse, BudgetVsActual
from services.auth_service import get_current_user
from services.budget_analytics_service import get_budget_vs_actual
from typing import List

router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.post("", response_model=BudgetResponse)
def create_budget(
    budget_data: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(Budget).filter(
        Budget.user_id == current_user.id,
        Budget.category_id == budget_data.category_id,
        Budget.month == budget_data.month,
        Budget.year == budget_data.year,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Budget already exists for this category/month")

    budget = Budget(
        user_id=current_user.id,
        category_id=budget_data.category_id,
        month=budget_data.month,
        year=budget_data.year,
        budgeted_amount=budget_data.budgeted_amount,
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)

    cat = db.query(Category).filter(Category.id == budget.category_id).first()
    return BudgetResponse(
        id=budget.id, user_id=budget.user_id, category_id=budget.category_id,
        category_name=cat.name if cat else None,
        month=budget.month, year=budget.year,
        budgeted_amount=budget.budgeted_amount, actual_amount=budget.actual_amount,
        status=budget.status, created_at=budget.created_at,
    )


@router.get("", response_model=List[BudgetResponse])
def list_budgets(
    month: int = Query(...), year: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    budgets = db.query(Budget).filter(
        Budget.user_id == current_user.id,
        Budget.month == month,
        Budget.year == year,
    ).all()

    cat_map = {c.id: c.name for c in db.query(Category).filter(Category.user_id == current_user.id).all()}

    return [
        BudgetResponse(
            id=b.id, user_id=b.user_id, category_id=b.category_id,
            category_name=cat_map.get(b.category_id),
            month=b.month, year=b.year,
            budgeted_amount=b.budgeted_amount, actual_amount=b.actual_amount,
            status=b.status, created_at=b.created_at,
        )
        for b in budgets
    ]


@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    update: BudgetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == current_user.id,
    ).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    if update.budgeted_amount is not None:
        budget.budgeted_amount = update.budgeted_amount

    db.commit()
    db.refresh(budget)

    cat = db.query(Category).filter(Category.id == budget.category_id).first()
    return BudgetResponse(
        id=budget.id, user_id=budget.user_id, category_id=budget.category_id,
        category_name=cat.name if cat else None,
        month=budget.month, year=budget.year,
        budgeted_amount=budget.budgeted_amount, actual_amount=budget.actual_amount,
        status=budget.status, created_at=budget.created_at,
    )


@router.get("/vs-actual", response_model=List[BudgetVsActual])
def budget_vs_actual(
    month: int = Query(...), year: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_budget_vs_actual(db, current_user.id, month, year)
