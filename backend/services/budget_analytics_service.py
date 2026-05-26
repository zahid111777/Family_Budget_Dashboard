import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import Dict, List, Optional
from models.transaction import Transaction
from models.budget import Budget
from models.category import Category
from models.savings_goal import SavingsGoal
from models.recurring_bill import RecurringBill


def get_monthly_overview(db: Session, user_id: int, month: int, year: int) -> Dict:
    """Full monthly financial overview."""
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id,
    ).all()

    if not transactions:
        return {
            "total_income": 0, "total_expenses": 0, "surplus": 0,
            "health_score": 0, "category_breakdown": [], "top_transactions": [],
        }

    df = pd.DataFrame([{
        "id": t.id,
        "type": t.transaction_type,
        "amount": t.amount,
        "category_id": t.category_id,
        "date": t.transaction_date,
        "description": t.description,
    } for t in transactions])

    df["date"] = pd.to_datetime(df["date"])
    month_df = df[(df["date"].dt.month == month) & (df["date"].dt.year == year)]

    total_income = float(month_df[month_df["type"] == "income"]["amount"].sum())
    total_expenses = float(month_df[month_df["type"] == "expense"]["amount"].sum())
    surplus = total_income - total_expenses

    # Category breakdown
    expense_df = month_df[month_df["type"] == "expense"]
    categories = db.query(Category).filter(Category.user_id == user_id).all()
    cat_map = {c.id: c.name for c in categories}

    category_breakdown = []
    if not expense_df.empty:
        cat_totals = expense_df.groupby("category_id")["amount"].sum().sort_values(ascending=False)
        for cat_id, total in cat_totals.items():
            category_breakdown.append({
                "category_id": int(cat_id) if cat_id else None,
                "category_name": cat_map.get(cat_id, "Uncategorized"),
                "amount": float(total),
                "percentage": float(total / total_expenses * 100) if total_expenses > 0 else 0,
            })

    # Top 5 largest transactions
    top_transactions = []
    if not month_df.empty:
        top5 = month_df.nlargest(5, "amount")
        for _, row in top5.iterrows():
            top_transactions.append({
                "id": int(row["id"]),
                "description": row["description"],
                "amount": float(row["amount"]),
                "type": row["type"],
                "date": row["date"].strftime("%Y-%m-%d"),
            })

    # Health score
    health_score = calculate_health_score(db, user_id, month, year, total_income, total_expenses, surplus)

    return {
        "month": month, "year": year,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "surplus": surplus,
        "health_score": health_score,
        "category_breakdown": category_breakdown,
        "top_transactions": top_transactions,
    }


def calculate_health_score(db: Session, user_id: int, month: int, year: int,
                           total_income: float, total_expenses: float, surplus: float) -> float:
    """Financial health score 0-100."""
    score = 0.0

    # Savings rate (40 points max)
    if total_income > 0:
        savings_rate = surplus / total_income
        score += min(savings_rate * 100, 40)

    # Budget adherence (30 points)
    budgets = db.query(Budget).filter(
        Budget.user_id == user_id, Budget.month == month, Budget.year == year
    ).all()
    if budgets:
        within_budget = sum(1 for b in budgets if b.actual_amount <= b.budgeted_amount)
        score += (within_budget / len(budgets)) * 30

    # Savings goal progress (15 points)
    goals = db.query(SavingsGoal).filter(
        SavingsGoal.user_id == user_id, SavingsGoal.is_active == True
    ).all()
    if goals:
        avg_progress = np.mean([
            min(g.current_amount / g.target_amount, 1.0) if g.target_amount > 0 else 0
            for g in goals
        ])
        score += avg_progress * 15

    # Bills (15 points) - simplified: just check if bills exist
    bills = db.query(RecurringBill).filter(
        RecurringBill.user_id == user_id, RecurringBill.is_active == True
    ).all()
    if bills:
        score += 15  # Full marks if tracking bills
    else:
        score += 7.5  # Half if no bills tracked

    return round(min(score, 100), 1)


def get_category_trend(db: Session, user_id: int, months: int = 6) -> List[Dict]:
    """Category spending trend over N months."""
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == "expense",
    ).all()

    if not transactions:
        return []

    df = pd.DataFrame([{
        "amount": t.amount,
        "category_id": t.category_id,
        "date": t.transaction_date,
    } for t in transactions])

    df["date"] = pd.to_datetime(df["date"])
    df["month_year"] = df["date"].dt.to_period("M")

    # Get last N months
    periods = sorted(df["month_year"].unique())[-months:]
    df = df[df["month_year"].isin(periods)]

    categories = db.query(Category).filter(Category.user_id == user_id).all()
    cat_map = {c.id: c.name for c in categories}

    result = []
    for period in periods:
        period_data = {"month": str(period)}
        period_df = df[df["month_year"] == period]
        for cat in categories:
            cat_total = period_df[period_df["category_id"] == cat.id]["amount"].sum()
            period_data[cat.name] = float(cat_total)
        result.append(period_data)

    return result


def get_spending_heatmap(db: Session, user_id: int) -> List[Dict]:
    """Day-of-week spending distribution using counting sort."""
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == "expense",
    ).all()

    if not transactions:
        return [{"day": i, "day_name": d, "total": 0, "count": 0}
                for i, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])]

    # Counting sort on days 0-6
    day_totals = [0.0] * 7
    day_counts = [0] * 7
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    for t in transactions:
        day = t.transaction_date.weekday()  # 0=Mon, 6=Sun
        day_totals[day] += t.amount
        day_counts[day] += 1

    return [
        {"day": i, "day_name": day_names[i], "total": round(day_totals[i], 2), "count": day_counts[i]}
        for i in range(7)
    ]


def get_budget_vs_actual(db: Session, user_id: int, month: int, year: int) -> List[Dict]:
    """Budget vs actual per category."""
    budgets = db.query(Budget).filter(
        Budget.user_id == user_id, Budget.month == month, Budget.year == year
    ).all()

    categories = db.query(Category).filter(Category.user_id == user_id).all()
    cat_map = {c.id: c.name for c in categories}

    # Compute actual amounts from transactions
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == "expense",
    ).all()

    df = pd.DataFrame([{
        "amount": t.amount,
        "category_id": t.category_id,
        "date": t.transaction_date,
    } for t in transactions]) if transactions else pd.DataFrame()

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        month_df = df[(df["date"].dt.month == month) & (df["date"].dt.year == year)]
        actual_by_cat = month_df.groupby("category_id")["amount"].sum().to_dict() if not month_df.empty else {}
    else:
        actual_by_cat = {}

    result = []
    for budget in budgets:
        actual = actual_by_cat.get(budget.category_id, 0.0)
        pct = (actual / budget.budgeted_amount * 100) if budget.budgeted_amount > 0 else 0
        if pct < 80:
            status = "under_budget"
        elif pct <= 100:
            status = "on_target"
        else:
            status = "over_budget"

        # Update budget record
        budget.actual_amount = actual
        budget.status = status

        result.append({
            "category_id": budget.category_id,
            "category_name": cat_map.get(budget.category_id, "Unknown"),
            "budgeted_amount": budget.budgeted_amount,
            "actual_amount": round(actual, 2),
            "percentage": round(pct, 1),
            "status": status,
        })

    db.commit()
    return result
