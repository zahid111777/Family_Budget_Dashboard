from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.llm import QARequest, InsightResponse
from services.auth_service import get_current_user
from services.insight_service import (
    generate_monthly_summary, explain_anomaly,
    generate_saving_tips, answer_question,
)

router = APIRouter(prefix="/insights", tags=["AI Insights"])


@router.post("/monthly", response_model=InsightResponse)
def monthly_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_monthly_summary(db, current_user.id)


@router.post("/anomaly/{category_id}", response_model=InsightResponse)
def anomaly_explanation(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return explain_anomaly(db, current_user.id, category_id)


@router.post("/saving-tips", response_model=InsightResponse)
def saving_tips(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_saving_tips(db, current_user.id)


@router.post("/qa", response_model=InsightResponse)
def qa(
    request: QARequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return answer_question(db, current_user.id, request.question)
