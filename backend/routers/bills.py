from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.recurring_bill import RecurringBill
from schemas.bill import BillCreate, BillUpdate, BillResponse, UpcomingBill
from services.auth_service import get_current_user
from typing import List
from datetime import date, timedelta

router = APIRouter(prefix="/bills", tags=["Bills"])


@router.post("", response_model=BillResponse)
def create_bill(
    bill_data: BillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if bill_data.due_day < 1 or bill_data.due_day > 28:
        raise HTTPException(status_code=400, detail="Due day must be between 1 and 28")

    bill = RecurringBill(
        user_id=current_user.id,
        name=bill_data.name,
        amount=bill_data.amount,
        due_day=bill_data.due_day,
        frequency=bill_data.frequency,
        category_id=bill_data.category_id,
        auto_remind_days_before=bill_data.auto_remind_days_before,
    )
    db.add(bill)
    db.commit()
    db.refresh(bill)
    return bill


@router.get("", response_model=List[BillResponse])
def list_bills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(RecurringBill).filter(RecurringBill.user_id == current_user.id).all()


@router.put("/{bill_id}", response_model=BillResponse)
def update_bill(
    bill_id: int,
    update: BillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bill = db.query(RecurringBill).filter(
        RecurringBill.id == bill_id,
        RecurringBill.user_id == current_user.id,
    ).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    for field, value in update.model_dump(exclude_unset=True).items():
        if field == "due_day" and value is not None:
            if value < 1 or value > 28:
                raise HTTPException(status_code=400, detail="Due day must be between 1 and 28")
        setattr(bill, field, value)

    db.commit()
    db.refresh(bill)
    return bill


@router.delete("/{bill_id}")
def delete_bill(
    bill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bill = db.query(RecurringBill).filter(
        RecurringBill.id == bill_id,
        RecurringBill.user_id == current_user.id,
    ).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    db.delete(bill)
    db.commit()
    return {"message": "Bill deleted"}


@router.get("/upcoming", response_model=List[UpcomingBill])
def upcoming_bills(
    days: int = Query(default=30, ge=1, le=90),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bills = db.query(RecurringBill).filter(
        RecurringBill.user_id == current_user.id,
        RecurringBill.is_active == True,
    ).all()

    today = date.today()
    upcoming = []

    for bill in bills:
        # Calculate next due date
        try:
            due_date = date(today.year, today.month, bill.due_day)
        except ValueError:
            due_date = date(today.year, today.month, 28)

        if due_date < today:
            # Move to next month
            if today.month == 12:
                due_date = date(today.year + 1, 1, bill.due_day)
            else:
                try:
                    due_date = date(today.year, today.month + 1, bill.due_day)
                except ValueError:
                    due_date = date(today.year, today.month + 1, 28)

        days_until = (due_date - today).days
        if days_until <= days:
            if days_until < 0:
                status = "overdue"
            elif days_until == 0:
                status = "due_today"
            else:
                status = "upcoming"

            upcoming.append(UpcomingBill(
                id=bill.id,
                name=bill.name,
                amount=bill.amount,
                due_date=due_date.strftime("%Y-%m-%d"),
                days_until_due=days_until,
                status=status,
            ))

    upcoming.sort(key=lambda x: x.days_until_due)
    return upcoming
