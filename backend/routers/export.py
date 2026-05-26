from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services.auth_service import get_current_user
from services.report_service import generate_monthly_report
import io

router = APIRouter(prefix="/export", tags=["Export"])


@router.get("/report")
def download_report(
    month: int = Query(...), year: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pdf_bytes = generate_monthly_report(db, current_user.id, month, year)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=budget_report_{month}_{year}.pdf"},
    )
