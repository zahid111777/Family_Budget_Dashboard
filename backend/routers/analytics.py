from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services.auth_service import get_current_user
from services.budget_analytics_service import (
    get_monthly_overview, get_category_trend,
    get_spending_heatmap, calculate_health_score,
)
from services.anomaly_service import detect_anomalies

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview")
def monthly_overview(
    month: int = Query(...), year: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_monthly_overview(db, current_user.id, month, year)


@router.get("/category-breakdown")
def category_breakdown(
    months: int = Query(default=6, ge=1, le=12),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_category_trend(db, current_user.id, months)


@router.get("/anomalies")
def spending_anomalies(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return detect_anomalies(db, current_user.id)


@router.get("/health-score")
def health_score(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import date
    today = date.today()
    overview = get_monthly_overview(db, current_user.id, today.month, today.year)
    score = overview["health_score"]
    return {
        "score": score,
        "rating": "good" if score >= 70 else "fair" if score >= 40 else "poor",
    }


@router.get("/heatmap")
def spending_heatmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_spending_heatmap(db, current_user.id)
