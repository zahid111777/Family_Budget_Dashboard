from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.transaction import Transaction
from models.category import Category
from models.budget import Budget
from schemas.transaction import TransactionCreate, TransactionUpdate, TransactionResponse
from services.auth_service import get_current_user
from services.csv_import_service import parse_csv, preview_csv, compute_hash
from services.categorization_service import categorize_transactions
from datetime import date, datetime
from typing import Optional, List

router = APIRouter(prefix="/transactions", tags=["Transactions"])


def update_budget_actual(db: Session, user_id: int, category_id: int, tx_date: date):
    """Update budget actual_amount when transactions change."""
    if not category_id:
        return
    budget = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.category_id == category_id,
        Budget.month == tx_date.month,
        Budget.year == tx_date.year,
    ).first()
    if budget:
        total = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.category_id == category_id,
            Transaction.transaction_type == "expense",
        ).all()
        import pandas as pd
        if total:
            df = pd.DataFrame([{"amount": t.amount, "date": t.transaction_date} for t in total])
            df["date"] = pd.to_datetime(df["date"])
            month_total = df[(df["date"].dt.month == tx_date.month) & (df["date"].dt.year == tx_date.year)]["amount"].sum()
            budget.actual_amount = float(month_total)
            if budget.actual_amount < budget.budgeted_amount * 0.8:
                budget.status = "under_budget"
            elif budget.actual_amount <= budget.budgeted_amount:
                budget.status = "on_target"
            else:
                budget.status = "over_budget"
            db.commit()


@router.post("", response_model=TransactionResponse)
def create_transaction(
    tx: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if tx.transaction_type == "income" and tx.amount < 0:
        raise HTTPException(status_code=400, detail="Income amount must be positive")

    transaction = Transaction(
        user_id=current_user.id,
        category_id=tx.category_id,
        transaction_type=tx.transaction_type,
        amount=abs(tx.amount),
        description=tx.description,
        transaction_date=tx.transaction_date,
        payment_method=tx.payment_method,
        is_recurring=tx.is_recurring,
        tags=tx.tags,
        source="manual",
        transaction_hash=compute_hash(str(tx.transaction_date), abs(tx.amount), tx.description or ""),
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    update_budget_actual(db, current_user.id, tx.category_id, tx.transaction_date)

    # Get category name
    cat_name = None
    if transaction.category_id:
        cat = db.query(Category).filter(Category.id == transaction.category_id).first()
        cat_name = cat.name if cat else None

    return TransactionResponse(
        id=transaction.id,
        user_id=transaction.user_id,
        category_id=transaction.category_id,
        category_name=cat_name,
        transaction_type=transaction.transaction_type,
        amount=transaction.amount,
        description=transaction.description,
        transaction_date=transaction.transaction_date,
        payment_method=transaction.payment_method,
        is_recurring=transaction.is_recurring,
        tags=transaction.tags,
        source=transaction.source,
        created_at=transaction.created_at,
    )


@router.get("", response_model=List[TransactionResponse])
def list_transactions(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category_id: Optional[int] = None,
    transaction_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Transaction).filter(Transaction.user_id == current_user.id)

    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)
    if category_id:
        query = query.filter(Transaction.category_id == category_id)
    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type)

    transactions = query.order_by(Transaction.transaction_date.desc()).all()

    cat_map = {c.id: c.name for c in db.query(Category).filter(Category.user_id == current_user.id).all()}

    return [
        TransactionResponse(
            id=t.id,
            user_id=t.user_id,
            category_id=t.category_id,
            category_name=cat_map.get(t.category_id),
            transaction_type=t.transaction_type,
            amount=t.amount,
            description=t.description,
            transaction_date=t.transaction_date,
            payment_method=t.payment_method,
            is_recurring=t.is_recurring,
            tags=t.tags,
            source=t.source,
            created_at=t.created_at,
        )
        for t in transactions
    ]


@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: int,
    update: TransactionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tx = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id,
    ).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    old_cat_id = tx.category_id
    old_date = tx.transaction_date

    for field, value in update.model_dump(exclude_unset=True).items():
        setattr(tx, field, value)

    db.commit()
    db.refresh(tx)

    # Update budgets for old and new categories
    update_budget_actual(db, current_user.id, old_cat_id, old_date)
    if tx.category_id != old_cat_id:
        update_budget_actual(db, current_user.id, tx.category_id, tx.transaction_date)

    cat_name = None
    if tx.category_id:
        cat = db.query(Category).filter(Category.id == tx.category_id).first()
        cat_name = cat.name if cat else None

    return TransactionResponse(
        id=tx.id, user_id=tx.user_id, category_id=tx.category_id,
        category_name=cat_name, transaction_type=tx.transaction_type,
        amount=tx.amount, description=tx.description,
        transaction_date=tx.transaction_date, payment_method=tx.payment_method,
        is_recurring=tx.is_recurring, tags=tx.tags, source=tx.source,
        created_at=tx.created_at,
    )


@router.delete("/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tx = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id,
    ).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    cat_id = tx.category_id
    tx_date = tx.transaction_date

    db.delete(tx)
    db.commit()

    update_budget_actual(db, current_user.id, cat_id, tx_date)

    return {"message": "Transaction deleted"}


@router.post("/import")
async def import_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = await file.read()

    # Check for preview mode
    preview = preview_csv(content)
    if "error" in preview:
        raise HTTPException(status_code=400, detail=preview["error"])

    # Parse CSV
    rows, dup_count, errors = parse_csv(content)

    # Check for existing hashes in DB
    existing_hashes = {
        t.transaction_hash for t in
        db.query(Transaction).filter(Transaction.user_id == current_user.id).all()
        if t.transaction_hash
    }

    db_dup_count = 0
    imported = []
    for row in rows:
        if row["transaction_hash"] in existing_hashes:
            db_dup_count += 1
            continue

        tx = Transaction(
            user_id=current_user.id,
            transaction_type=row["transaction_type"],
            amount=row["amount"],
            description=row["description"],
            transaction_date=datetime.strptime(row["transaction_date"], "%Y-%m-%d").date(),
            source="csv_import",
            transaction_hash=row["transaction_hash"],
        )
        db.add(tx)
        imported.append(tx)

    db.commit()

    return {
        "imported_count": len(imported),
        "csv_duplicates_skipped": dup_count,
        "db_duplicates_skipped": db_dup_count,
        "errors": errors,
        "preview": preview,
    }


@router.post("/categorize")
def categorize_uncategorized(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uncategorized = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.category_id == None,
    ).all()

    if not uncategorized:
        return {"message": "No uncategorized transactions", "categorized_count": 0}

    categories = db.query(Category).filter(Category.user_id == current_user.id).all()
    cat_names = [c.name for c in categories]
    cat_name_to_id = {c.name: c.id for c in categories}

    # Get past categorized for trie building
    past = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.category_id != None,
    ).all()
    past_data = []
    for t in past:
        cat = next((c for c in categories if c.id == t.category_id), None)
        if cat:
            past_data.append({"description": t.description, "category_name": cat.name})

    descriptions = [t.description or "" for t in uncategorized]
    results = categorize_transactions(descriptions, cat_names, past_data)

    categorized_count = 0
    for tx in uncategorized:
        cat_name = results.get(tx.description or "", "Other")
        cat_id = cat_name_to_id.get(cat_name)
        if cat_id:
            tx.category_id = cat_id
            categorized_count += 1

    db.commit()

    return {"message": f"Categorized {categorized_count} transactions", "categorized_count": categorized_count}
