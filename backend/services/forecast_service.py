import numpy as np
from datetime import date, timedelta
from typing import Dict, Optional
from sqlalchemy.orm import Session
from models.savings_goal import SavingsGoal
from models.transaction import Transaction
import pandas as pd


def forecast_savings(db: Session, user_id: int, goal_id: int) -> Dict:
    """
    Savings timeline projection with three scenarios.
    Uses binary search for break-even month.
    """
    goal = db.query(SavingsGoal).filter(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == user_id,
    ).first()

    if not goal:
        return {"error": "Goal not found"}

    remaining = goal.target_amount - goal.current_amount
    if remaining <= 0:
        return {
            "goal_name": goal.name,
            "remaining": 0,
            "message": "Goal already reached!",
        }

    # Calculate actual surplus from last 3 months
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id,
    ).all()

    monthly_surpluses = []
    if transactions:
        df = pd.DataFrame([{
            "type": t.transaction_type,
            "amount": t.amount,
            "date": t.transaction_date,
        } for t in transactions])

        df["date"] = pd.to_datetime(df["date"])
        df["month_year"] = df["date"].dt.to_period("M")

        for period in sorted(df["month_year"].unique())[-3:]:
            month_df = df[df["month_year"] == period]
            income = month_df[month_df["type"] == "income"]["amount"].sum()
            expense = month_df[month_df["type"] == "expense"]["amount"].sum()
            monthly_surpluses.append(float(income - expense))

    # Use contribution or surplus data
    if monthly_surpluses and any(s > 0 for s in monthly_surpluses):
        optimistic = max(monthly_surpluses)
        realistic = np.mean(monthly_surpluses)
        pessimistic = min(s for s in monthly_surpluses if s > 0) if any(s > 0 for s in monthly_surpluses) else 0
    elif goal.monthly_contribution and goal.monthly_contribution > 0:
        optimistic = goal.monthly_contribution * 1.2
        realistic = goal.monthly_contribution
        pessimistic = goal.monthly_contribution * 0.8
    else:
        return {
            "goal_name": goal.name,
            "remaining": round(remaining, 2),
            "message": "No contribution or surplus data available for projection.",
        }

    def months_to_goal(monthly_amount: float) -> Optional[float]:
        if monthly_amount <= 0:
            return None
        return remaining / monthly_amount

    def date_from_months(m: Optional[float]) -> Optional[str]:
        if m is None:
            return None
        target = date.today() + timedelta(days=int(m * 30.44))
        return target.strftime("%Y-%m-%d")

    opt_months = months_to_goal(optimistic)
    real_months = months_to_goal(realistic)
    pess_months = months_to_goal(pessimistic)

    # Required monthly if target_date is set
    required_monthly = None
    if goal.target_date:
        months_left = (goal.target_date.year - date.today().year) * 12 + (goal.target_date.month - date.today().month)
        if months_left > 0:
            required_monthly = round(remaining / months_left, 2)

    return {
        "goal_name": goal.name,
        "remaining": round(remaining, 2),
        "optimistic_months": round(opt_months, 1) if opt_months else None,
        "realistic_months": round(real_months, 1) if real_months else None,
        "pessimistic_months": round(pess_months, 1) if pess_months else None,
        "optimistic_date": date_from_months(opt_months),
        "realistic_date": date_from_months(real_months),
        "pessimistic_date": date_from_months(pess_months),
        "required_monthly": required_monthly,
    }
