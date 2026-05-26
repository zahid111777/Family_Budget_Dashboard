from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.savings_goal import SavingsGoal
from schemas.savings import SavingsGoalCreate, SavingsGoalUpdate, SavingsGoalResponse, ContributionRequest, SavingsForecast
from services.auth_service import get_current_user
from services.forecast_service import forecast_savings
from typing import List

router = APIRouter(prefix="/savings", tags=["Savings Goals"])


@router.post("", response_model=SavingsGoalResponse)
def create_goal(
    goal: SavingsGoalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sg = SavingsGoal(
        user_id=current_user.id,
        name=goal.name,
        target_amount=goal.target_amount,
        current_amount=goal.current_amount,
        monthly_contribution=goal.monthly_contribution,
        target_date=goal.target_date,
        priority=goal.priority,
    )
    db.add(sg)
    db.commit()
    db.refresh(sg)

    progress = (sg.current_amount / sg.target_amount * 100) if sg.target_amount > 0 else 0
    return SavingsGoalResponse(
        **{k: v for k, v in sg.__dict__.items() if not k.startswith("_")},
        progress_percentage=round(progress, 1),
    )


@router.get("", response_model=List[SavingsGoalResponse])
def list_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goals = db.query(SavingsGoal).filter(SavingsGoal.user_id == current_user.id).all()
    result = []
    for g in goals:
        progress = (g.current_amount / g.target_amount * 100) if g.target_amount > 0 else 0
        result.append(SavingsGoalResponse(
            **{k: v for k, v in g.__dict__.items() if not k.startswith("_")},
            progress_percentage=round(progress, 1),
        ))
    return result


@router.put("/{goal_id}", response_model=SavingsGoalResponse)
def update_goal(
    goal_id: int,
    update: SavingsGoalUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.query(SavingsGoal).filter(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == current_user.id,
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found")

    for field, value in update.model_dump(exclude_unset=True).items():
        setattr(goal, field, value)

    db.commit()
    db.refresh(goal)

    progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
    return SavingsGoalResponse(
        **{k: v for k, v in goal.__dict__.items() if not k.startswith("_")},
        progress_percentage=round(progress, 1),
    )


@router.post("/{goal_id}/contribute", response_model=SavingsGoalResponse)
def contribute(
    goal_id: int,
    contrib: ContributionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.query(SavingsGoal).filter(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == current_user.id,
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found")

    goal.current_amount += contrib.amount
    db.commit()
    db.refresh(goal)

    progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
    return SavingsGoalResponse(
        **{k: v for k, v in goal.__dict__.items() if not k.startswith("_")},
        progress_percentage=round(progress, 1),
    )


@router.delete("/{goal_id}")
def delete_goal(
    goal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.query(SavingsGoal).filter(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == current_user.id,
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Savings goal not found")

    db.delete(goal)
    db.commit()
    return {"message": "Savings goal deleted"}


@router.get("/{goal_id}/forecast")
def get_forecast(
    goal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return forecast_savings(db, current_user.id, goal_id)
