import numpy as np
from scipy import stats
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import Dict, List
from models.transaction import Transaction
from models.category import Category
import pandas as pd


def detect_anomalies(db: Session, user_id: int) -> List[Dict]:
    """
    Detect spending anomalies using Z-score per category.
    Z > 1.8 = moderate, Z > 2.5 = severe.
    """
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
        "description": t.description,
    } for t in transactions])

    df["date"] = pd.to_datetime(df["date"])
    df["month_year"] = df["date"].dt.to_period("M")

    categories = db.query(Category).filter(Category.user_id == user_id).all()
    cat_map = {c.id: c.name for c in categories}

    current_period = pd.Period(date.today(), freq="M")
    anomalies = []

    for cat in categories:
        cat_df = df[df["category_id"] == cat.id]
        if cat_df.empty:
            continue

        monthly = cat_df.groupby("month_year")["amount"].sum()
        if len(monthly) < 3:
            continue

        # Rolling 3-month average
        recent_months = sorted(monthly.index)[-4:]  # last 4 months (3 for avg + current)
        if current_period not in monthly.index:
            continue

        current_spending = monthly[current_period]
        historical = monthly[monthly.index != current_period].tail(3)

        if len(historical) < 2:
            continue

        mean = historical.mean()
        std = historical.std()

        if std == 0:
            continue

        z_score = (current_spending - mean) / std

        if z_score > 1.8:
            severity = "severe" if z_score > 2.5 else "moderate"

            # Top 3 transactions in anomalous category this month
            current_month_txs = cat_df[cat_df["month_year"] == current_period]
            top_txs = current_month_txs.nlargest(3, "amount")[["description", "amount"]].to_dict("records")

            anomalies.append({
                "category_id": cat.id,
                "category_name": cat_map.get(cat.id, "Unknown"),
                "current_month_spending": round(float(current_spending), 2),
                "three_month_average": round(float(mean), 2),
                "z_score": round(float(z_score), 2),
                "severity": severity,
                "top_transactions": top_txs,
            })

    # Deficit alert: total spending > total income this month
    current_month_df = df[df["month_year"] == current_period]
    income_txs = db.query(Transaction).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == "income",
    ).all()

    if income_txs:
        income_df = pd.DataFrame([{
            "amount": t.amount,
            "date": t.transaction_date,
        } for t in income_txs])
        income_df["date"] = pd.to_datetime(income_df["date"])
        income_df["month_year"] = income_df["date"].dt.to_period("M")
        current_income = income_df[income_df["month_year"] == current_period]["amount"].sum()
        current_expenses = current_month_df["amount"].sum() if not current_month_df.empty else 0

        if current_expenses > current_income and current_income > 0:
            anomalies.append({
                "category_id": None,
                "category_name": "TOTAL BUDGET",
                "current_month_spending": round(float(current_expenses), 2),
                "three_month_average": round(float(current_income), 2),
                "z_score": 0,
                "severity": "deficit",
                "top_transactions": [],
            })

    return anomalies
