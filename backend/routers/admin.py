from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.user import UserResponse
from services.auth_service import require_admin, hash_password
from pydantic import BaseModel
from typing import List


class PasswordResetRequest(BaseModel):
    new_password: str

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def platform_stats(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    from models.transaction import Transaction
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_transactions = db.query(Transaction).count()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_transactions": total_transactions,
    }


@router.get("/users", response_model=List[UserResponse])
def list_users(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return db.query(User).all()


@router.put("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate yourself")

    user.is_active = False
    db.commit()
    return {"message": f"User {user.email} deactivated"}


@router.put("/users/{user_id}/reset-password")
def reset_user_password(
    user_id: int,
    body: PasswordResetRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.hashed_password = hash_password(body.new_password)
    db.commit()
    return {"message": f"Password for {user.email} has been reset"}
