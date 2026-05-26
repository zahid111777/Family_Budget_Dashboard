from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.category import Category
from models.transaction import Transaction
from schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from services.auth_service import get_current_user
from typing import List

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=List[CategoryResponse])
def list_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(Category).filter(Category.user_id == current_user.id).all()


@router.post("", response_model=CategoryResponse)
def create_category(
    cat: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category = Category(
        user_id=current_user.id,
        name=cat.name,
        icon=cat.icon,
        category_type=cat.category_type,
        color=cat.color,
        is_default=False,
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    update: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cat = db.query(Category).filter(
        Category.id == category_id,
        Category.user_id == current_user.id,
    ).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    for field, value in update.model_dump(exclude_unset=True).items():
        setattr(cat, field, value)

    db.commit()
    db.refresh(cat)
    return cat


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cat = db.query(Category).filter(
        Category.id == category_id,
        Category.user_id == current_user.id,
    ).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    # Reassign transactions to "Other" before deleting
    other_cat = db.query(Category).filter(
        Category.user_id == current_user.id,
        Category.name == "Other",
    ).first()

    txs = db.query(Transaction).filter(Transaction.category_id == category_id).all()
    if txs:
        if not other_cat:
            raise HTTPException(status_code=400, detail="Cannot delete: transactions exist and no 'Other' category found")
        for tx in txs:
            tx.category_id = other_cat.id

    db.delete(cat)
    db.commit()
    return {"message": "Category deleted", "reassigned_transactions": len(txs)}
