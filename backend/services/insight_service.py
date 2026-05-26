import json
import logging
from typing import Dict
from sqlalchemy.orm import Session
from services.llm_service import call_llm
from services.budget_analytics_service import get_monthly_overview, get_budget_vs_actual
from services.anomaly_service import detect_anomalies
from datetime import date

logger = logging.getLogger(__name__)


def generate_monthly_summary(db: Session, user_id: int, month: int = None, year: int = None) -> Dict:
    """Generate AI monthly financial summary."""
    if not month:
        month = date.today().month
    if not year:
        year = date.today().year

    overview = get_monthly_overview(db, user_id, month, year)
    budget_comparison = get_budget_vs_actual(db, user_id, month, year)

    system_prompt = (
        "You are a friendly family financial advisor. Write a 150-word monthly summary. "
        "Reference exact numbers. Identify the single biggest opportunity to save money. "
        "Give one specific, actionable recommendation personalized to their spending pattern."
    )

    user_content = json.dumps({
        "month": month, "year": year,
        "total_income": overview["total_income"],
        "total_expenses": overview["total_expenses"],
        "surplus_deficit": overview["surplus"],
        "health_score": overview["health_score"],
        "top_categories": overview["category_breakdown"][:5],
        "budget_adherence": budget_comparison,
        "top_transactions": overview["top_transactions"],
    }, default=str)

    result = call_llm(system_prompt, user_content)
    return {
        "content": result["content"],
        "provider": result["provider"],
        "insight_type": "monthly_summary",
    }


def explain_anomaly(db: Session, user_id: int, category_id: int) -> Dict:
    """Explain a spending spike for a category."""
    anomalies = detect_anomalies(db, user_id)
    anomaly = next((a for a in anomalies if a["category_id"] == category_id), None)

    if not anomaly:
        return {"content": "No anomaly detected for this category.", "provider": "none", "insight_type": "anomaly"}

    system_prompt = (
        "Explain in 3-4 sentences what happened with this spending spike, "
        "whether it's likely a one-off or a trend forming, and what to do about it."
    )

    user_content = json.dumps(anomaly, default=str)

    result = call_llm(system_prompt, user_content)
    return {
        "content": result["content"],
        "provider": result["provider"],
        "insight_type": "anomaly_explanation",
    }


def generate_saving_tips(db: Session, user_id: int) -> Dict:
    """Generate 5 personalized saving tips."""
    today = date.today()
    overview = get_monthly_overview(db, user_id, today.month, today.year)
    budget_comparison = get_budget_vs_actual(db, user_id, today.month, today.year)

    over_budget = [b for b in budget_comparison if b["status"] == "over_budget"]

    system_prompt = (
        "Generate 5 specific, numbered saving tips directly addressing their over-budget categories. "
        "Each tip must include estimated monthly saving amount. "
        "No generic tips — every tip must reference their specific spending."
    )

    user_content = json.dumps({
        "over_budget_categories": over_budget,
        "total_surplus_deficit": overview["surplus"],
        "savings_rate": round(overview["surplus"] / overview["total_income"] * 100, 1) if overview["total_income"] > 0 else 0,
        "total_expenses": overview["total_expenses"],
    }, default=str)

    result = call_llm(system_prompt, user_content)
    return {
        "content": result["content"],
        "provider": result["provider"],
        "insight_type": "saving_tips",
    }


def answer_question(db: Session, user_id: int, question: str) -> Dict:
    """Q&A about finances using pre-computed data."""
    today = date.today()
    overview = get_monthly_overview(db, user_id, today.month, today.year)

    system_prompt = (
        "You are a family financial advisor. Answer the user's question using ONLY the provided "
        "financial data. Be specific and reference exact numbers."
    )

    user_content = f"Financial Data:\n{json.dumps(overview, default=str)}\n\nQuestion: {question}"

    result = call_llm(system_prompt, user_content)
    return {
        "content": result["content"],
        "provider": result["provider"],
        "insight_type": "qa",
    }
