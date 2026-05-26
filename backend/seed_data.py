"""
Seed script — creates demo users and pre-populates all modules.

Users created
-------------
Admin  : asad.admin@budget.pk   / Admin@1234   (role=admin)
Demo   : hamza.iqbal@budget.pk  / Hamza@1234   (role=user)

Run from the backend/ directory:
    python seed_data.py
"""

import sys
import os
import hashlib
from datetime import date, timedelta

# Allow imports from backend/ without installing as package
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, engine, Base
from models.user import User
from models.category import Category
from models.transaction import Transaction
from models.budget import Budget
from models.savings_goal import SavingsGoal
from models.recurring_bill import RecurringBill
from services.auth_service import hash_password

# ── ensure tables exist ──────────────────────────────────────────────────────
from models import User, Category, Transaction, Budget, SavingsGoal, RecurringBill  # noqa: F811
Base.metadata.create_all(bind=engine)

db = SessionLocal()


# ── helpers ──────────────────────────────────────────────────────────────────
def _tx_hash(user_id: int, tx_date: date, amount: float, desc: str) -> str:
    raw = f"{user_id}|{tx_date}|{amount}|{desc}"
    return hashlib.sha256(raw.encode()).hexdigest()


def _exists(model, **kwargs):
    return db.query(model).filter_by(**kwargs).first()


# ── 1. ADMIN USER ─────────────────────────────────────────────────────────────
admin_email = "asad.admin@budget.pk"
if not _exists(User, email=admin_email):
    admin = User(
        full_name="Asad Mahmood",
        email=admin_email,
        hashed_password=hash_password("Admin@1234"),
        role="admin",
        household_name="Mahmood Family",
        currency="PKR",
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    print(f"✓ Admin created  → {admin_email}")
else:
    print(f"  Admin already exists → {admin_email}")


# ── 2. DEMO USER ──────────────────────────────────────────────────────────────
demo_email = "hamza.iqbal@budget.pk"
if not _exists(User, email=demo_email):
    demo = User(
        full_name="Hamza Iqbal",
        email=demo_email,
        hashed_password=hash_password("Hamza@1234"),
        role="user",
        household_name="Iqbal Family",
        currency="PKR",
        is_active=True,
    )
    db.add(demo)
    db.commit()
    db.refresh(demo)
    print(f"✓ Demo user created → {demo_email}")
else:
    print(f"  Demo user already exists → {demo_email}")

demo = db.query(User).filter_by(email=demo_email).first()
UID = demo.id


# ── 3. CATEGORIES ─────────────────────────────────────────────────────────────
EXPENSE_CATS = [
    ("Groceries",      "🛒",  "#22C55E"),
    ("Dining Out",     "🍽️",  "#EF4444"),
    ("Transport",      "🚗",  "#3B82F6"),
    ("Utilities",      "💡",  "#EAB308"),
    ("Rent",           "🏠",  "#8B5CF6"),
    ("Healthcare",     "🏥",  "#EC4899"),
    ("Education",      "📚",  "#06B6D4"),
    ("Entertainment",  "🎬",  "#F97316"),
    ("Shopping",       "🛍️",  "#14B8A6"),
    ("Personal Care",  "💇",  "#A855F7"),
    ("Insurance",      "🛡️",  "#6366F1"),
    ("Mobile Bills",   "📱",  "#F43F5E"),
    ("Other",          "📦",  "#6B7280"),
]

INCOME_CATS = [
    ("Salary",        "💰", "#22C55E"),
    ("Freelance",     "💻", "#3B82F6"),
    ("Investment",    "📈", "#EAB308"),
    ("Other Income",  "💵", "#6B7280"),
]

cat_map: dict[str, int] = {}   # name → category id

for name, icon, color in EXPENSE_CATS:
    row = _exists(Category, user_id=UID, name=name)
    if not row:
        row = Category(user_id=UID, name=name, icon=icon, color=color,
                       category_type="expense", is_default=True)
        db.add(row)
        db.commit()
        db.refresh(row)
    cat_map[name] = row.id

for name, icon, color in INCOME_CATS:
    row = _exists(Category, user_id=UID, name=name)
    if not row:
        row = Category(user_id=UID, name=name, icon=icon, color=color,
                       category_type="income", is_default=True)
        db.add(row)
        db.commit()
        db.refresh(row)
    cat_map[name] = row.id

print(f"✓ Categories seeded ({len(cat_map)} total)")


# ── 4. TRANSACTIONS (Dec 2025 – May 2026) ─────────────────────────────────────
# Each month: 1 salary + occasional freelance + typical household expenses

monthly_data = [
    # (year, month, day,  type,      category,          amount,     description,               method)
    # ── December 2025 ──
    (2025, 12,  1, "income",   "Salary",         120000, "Monthly Salary - Dec",        "bank_transfer"),
    (2025, 12,  8, "income",   "Freelance",        22000, "Web project payment",         "bank_transfer"),
    (2025, 12,  1, "expense",  "Rent",             35000, "House Rent Dec",              "bank_transfer"),
    (2025, 12,  3, "expense",  "Groceries",        17500, "Imtiaz Store groceries",      "debit_card"),
    (2025, 12,  5, "expense",  "Education",         8000, "School fees Dec",             "bank_transfer"),
    (2025, 12,  6, "expense",  "Transport",         9200, "Petrol + Uber rides",         "cash"),
    (2025, 12, 10, "expense",  "Utilities",         7800, "WAPDA electricity bill",      "mobile_wallet"),
    (2025, 12, 14, "expense",  "Dining Out",        4200, "Dinner at Salt n Pepper",     "credit_card"),
    (2025, 12, 15, "expense",  "Utilities",         3100, "SNGPL gas bill",              "mobile_wallet"),
    (2025, 12, 17, "expense",  "Shopping",         11500, "Outfitters winter clothes",   "credit_card"),
    (2025, 12, 20, "expense",  "Utilities",         2500, "PTCL internet",               "bank_transfer"),
    (2025, 12, 22, "expense",  "Healthcare",        4500, "Doctor consultation + meds",  "cash"),
    (2025, 12, 24, "expense",  "Entertainment",     3800, "Cinema + outing",             "cash"),
    (2025, 12, 26, "expense",  "Groceries",         9200, "Eid grocery run",             "cash"),
    (2025, 12, 28, "expense",  "Personal Care",     2100, "Salon + toiletries",          "cash"),
    (2025, 12, 28, "expense",  "Mobile Bills",      1500, "Jazz postpaid bill",          "mobile_wallet"),

    # ── January 2026 ──
    (2026,  1,  1, "income",   "Salary",          120000, "Monthly Salary - Jan",        "bank_transfer"),
    (2026,  1,  1, "expense",  "Rent",             35000, "House Rent Jan",              "bank_transfer"),
    (2026,  1,  5, "expense",  "Education",         8000, "School fees Jan",             "bank_transfer"),
    (2026,  1,  4, "expense",  "Groceries",        16200, "Carrefour groceries",         "debit_card"),
    (2026,  1,  7, "expense",  "Transport",        10500, "Petrol refill + rides",       "cash"),
    (2026,  1, 10, "expense",  "Utilities",         8200, "Electricity bill Jan",        "mobile_wallet"),
    (2026,  1, 12, "expense",  "Insurance",         3000, "Health insurance premium",    "bank_transfer"),
    (2026,  1, 14, "income",   "Freelance",         18000, "Logo design project",        "bank_transfer"),
    (2026,  1, 15, "expense",  "Utilities",         2900, "Gas bill Jan",                "mobile_wallet"),
    (2026,  1, 17, "expense",  "Dining Out",        3500, "Lunch at Kolachi",            "credit_card"),
    (2026,  1, 19, "expense",  "Shopping",          7800, "Khaadi sale",                 "credit_card"),
    (2026,  1, 20, "expense",  "Utilities",         2500, "Internet Jan",                "bank_transfer"),
    (2026,  1, 22, "expense",  "Groceries",         8100, "Monthly grocery top-up",      "cash"),
    (2026,  1, 24, "expense",  "Entertainment",     2400, "Netflix + gaming top-up",     "credit_card"),
    (2026,  1, 27, "expense",  "Personal Care",     1800, "Haircut + toiletries",        "cash"),
    (2026,  1, 28, "expense",  "Mobile Bills",      1500, "Jazz postpaid bill",          "mobile_wallet"),

    # ── February 2026 ──
    (2026,  2,  1, "income",   "Salary",          120000, "Monthly Salary - Feb",        "bank_transfer"),
    (2026,  2,  1, "expense",  "Rent",             35000, "House Rent Feb",              "bank_transfer"),
    (2026,  2,  3, "expense",  "Groceries",        15800, "Imtiaz Store Feb",            "debit_card"),
    (2026,  2,  5, "expense",  "Education",         8000, "School fees Feb",             "bank_transfer"),
    (2026,  2,  8, "expense",  "Transport",         9800, "Petrol + Careem rides",       "cash"),
    (2026,  2, 10, "expense",  "Utilities",         6900, "Electricity bill Feb",        "mobile_wallet"),
    (2026,  2, 12, "income",   "Freelance",         30000, "App UI design project",      "bank_transfer"),
    (2026,  2, 14, "expense",  "Dining Out",        5600, "Valentine dinner at Monal",   "credit_card"),
    (2026,  2, 15, "expense",  "Utilities",         2700, "Gas bill Feb",                "mobile_wallet"),
    (2026,  2, 17, "expense",  "Healthcare",        8500, "Lab tests + medicines",       "cash"),
    (2026,  2, 20, "expense",  "Utilities",         2500, "Internet Feb",                "bank_transfer"),
    (2026,  2, 21, "expense",  "Shopping",          9200, "J. clothing",                 "credit_card"),
    (2026,  2, 23, "expense",  "Entertainment",     1900, "Family outing Packages Mall", "cash"),
    (2026,  2, 25, "expense",  "Personal Care",     2300, "Salon + grooming",            "cash"),
    (2026,  2, 27, "expense",  "Mobile Bills",      1500, "Jazz postpaid bill",          "mobile_wallet"),
    (2026,  2, 28, "expense",  "Groceries",         7500, "Top-up groceries",            "cash"),

    # ── March 2026 ──
    (2026,  3,  1, "income",   "Salary",          125000, "Monthly Salary - Mar (raise)","bank_transfer"),
    (2026,  3,  1, "expense",  "Rent",             35000, "House Rent Mar",              "bank_transfer"),
    (2026,  3,  3, "expense",  "Groceries",        18400, "Metro Cash & Carry",          "debit_card"),
    (2026,  3,  5, "expense",  "Education",         8000, "School fees Mar",             "bank_transfer"),
    (2026,  3,  7, "expense",  "Transport",        11200, "Petrol + Uber",               "cash"),
    (2026,  3, 10, "expense",  "Utilities",         9100, "Electricity bill Mar",        "mobile_wallet"),
    (2026,  3, 15, "expense",  "Utilities",         3200, "Gas bill Mar",                "mobile_wallet"),
    (2026,  3, 18, "income",   "Freelance",         25000, "Website revamp project",     "bank_transfer"),
    (2026,  3, 18, "expense",  "Shopping",         14200, "Eid shopping at Alkaram",     "credit_card"),
    (2026,  3, 19, "expense",  "Dining Out",        6100, "Eid dinner at Jade",          "credit_card"),
    (2026,  3, 20, "expense",  "Utilities",         2500, "Internet Mar",                "bank_transfer"),
    (2026,  3, 22, "expense",  "Healthcare",        3200, "Pharmacy",                    "cash"),
    (2026,  3, 24, "expense",  "Entertainment",     3500, "Kids' amusement park",        "cash"),
    (2026,  3, 26, "expense",  "Personal Care",     2800, "Family salon visit",          "cash"),
    (2026,  3, 28, "expense",  "Mobile Bills",      1500, "Jazz postpaid bill",          "mobile_wallet"),
    (2026,  3, 30, "expense",  "Groceries",         8900, "End of month groceries",      "cash"),

    # ── April 2026 ──
    (2026,  4,  1, "income",   "Salary",          125000, "Monthly Salary - Apr",        "bank_transfer"),
    (2026,  4,  1, "expense",  "Rent",             35000, "House Rent Apr",              "bank_transfer"),
    (2026,  4,  4, "expense",  "Groceries",        16700, "Imtiaz Store Apr",            "debit_card"),
    (2026,  4,  5, "expense",  "Education",         8000, "School fees Apr",             "bank_transfer"),
    (2026,  4,  7, "expense",  "Transport",        10100, "Petrol + rides",              "cash"),
    (2026,  4,  9, "income",   "Investment",        8500, "Dividend from mutual fund",   "bank_transfer"),
    (2026,  4, 10, "expense",  "Utilities",         8700, "Electricity bill Apr",        "mobile_wallet"),
    (2026,  4, 14, "expense",  "Dining Out",        4800, "Dinner at Texas Roadhouse",   "credit_card"),
    (2026,  4, 15, "expense",  "Utilities",         3000, "Gas bill Apr",                "mobile_wallet"),
    (2026,  4, 17, "income",   "Freelance",         15000, "SEO consultation",           "bank_transfer"),
    (2026,  4, 19, "expense",  "Insurance",         3000, "Health insurance premium",    "bank_transfer"),
    (2026,  4, 20, "expense",  "Utilities",         2500, "Internet Apr",                "bank_transfer"),
    (2026,  4, 21, "expense",  "Shopping",          8600, "Khaadi sale + accessories",   "credit_card"),
    (2026,  4, 23, "expense",  "Entertainment",     2700, "Movie night + bowling",       "cash"),
    (2026,  4, 25, "expense",  "Healthcare",        2100, "Doctor visit",                "cash"),
    (2026,  4, 27, "expense",  "Personal Care",     2000, "Haircut + products",          "cash"),
    (2026,  4, 28, "expense",  "Mobile Bills",      1500, "Jazz postpaid bill",          "mobile_wallet"),
    (2026,  4, 29, "expense",  "Groceries",         9400, "End of month grocery run",    "cash"),

    # ── May 2026 (partial – up to today 12 May) ──
    (2026,  5,  1, "income",   "Salary",          125000, "Monthly Salary - May",        "bank_transfer"),
    (2026,  5,  1, "expense",  "Rent",             35000, "House Rent May",              "bank_transfer"),
    (2026,  5,  3, "expense",  "Groceries",        14200, "Carrefour groceries May",     "debit_card"),
    (2026,  5,  5, "expense",  "Education",         8000, "School fees May",             "bank_transfer"),
    (2026,  5,  7, "expense",  "Transport",         8500, "Petrol + rides",              "cash"),
    (2026,  5, 10, "expense",  "Utilities",         7600, "Electricity bill May",        "mobile_wallet"),
    (2026,  5, 10, "expense",  "Dining Out",        3200, "Lunch outing",                "credit_card"),
    (2026,  5, 11, "income",   "Freelance",         20000, "Mobile app screens project", "bank_transfer"),
    (2026,  5, 11, "expense",  "Healthcare",        1800, "Pharmacy run",                "cash"),
    (2026,  5, 12, "expense",  "Mobile Bills",      1500, "Jazz postpaid bill",          "mobile_wallet"),
]

added_tx = 0
for year, month, day, tx_type, cat_name, amount, desc, method in monthly_data:
    tx_date = date(year, month, day)
    cat_id = cat_map.get(cat_name)
    h = _tx_hash(UID, tx_date, amount, desc)
    if not _exists(Transaction, transaction_hash=h):
        tx = Transaction(
            user_id=UID,
            category_id=cat_id,
            transaction_type=tx_type,
            amount=float(amount),
            description=desc,
            transaction_date=tx_date,
            payment_method=method,
            is_recurring=False,
            source="manual",
            transaction_hash=h,
        )
        db.add(tx)
        added_tx += 1

db.commit()
print(f"✓ Transactions seeded ({added_tx} new)")


# ── 5. BUDGETS (May 2026) ──────────────────────────────────────────────────────
BUDGET_MONTH = 5
BUDGET_YEAR  = 2026

budgets_data = [
    # (category,          budgeted)
    ("Rent",              35000),
    ("Groceries",         18000),
    ("Transport",         10000),
    ("Utilities",          8000),
    ("Education",         10000),
    ("Dining Out",         5000),
    ("Shopping",          12000),
    ("Healthcare",         5000),
    ("Entertainment",      4000),
    ("Personal Care",      3000),
    ("Insurance",          3000),
    ("Mobile Bills",       2000),
]

added_bud = 0
for cat_name, budgeted in budgets_data:
    cat_id = cat_map.get(cat_name)
    if cat_id and not _exists(Budget, user_id=UID, category_id=cat_id,
                               month=BUDGET_MONTH, year=BUDGET_YEAR):
        # Calculate actual spent this month for this category
        actual = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == UID,
                Transaction.category_id == cat_id,
                Transaction.transaction_type == "expense",
            )
            .all()
        )
        spent = sum(
            t.amount for t in actual
            if t.transaction_date.month == BUDGET_MONTH
            and t.transaction_date.year == BUDGET_YEAR
        )
        if spent > budgeted * 1.05:
            status = "over_budget"
        elif spent > budgeted * 0.9:
            status = "on_target"
        else:
            status = "under_budget"

        b = Budget(
            user_id=UID,
            category_id=cat_id,
            month=BUDGET_MONTH,
            year=BUDGET_YEAR,
            budgeted_amount=float(budgeted),
            actual_amount=round(spent, 2),
            status=status,
        )
        db.add(b)
        added_bud += 1

db.commit()
print(f"✓ Budgets seeded ({added_bud} for May 2026)")


# ── 6. SAVINGS GOALS ──────────────────────────────────────────────────────────
savings_data = [
    # (name,                        target,    current,  monthly,  target_date,          priority)
    ("Hajj Fund",                  500_000,   152_000,  12000,  date(2027, 3, 1),  "high"),
    ("New Car – Suzuki Swift",   1_500_000,   325_000,  25000,  date(2028, 6, 1),  "medium"),
    ("Children's Education Fund", 2_000_000,   450_000,  18000,  date(2032, 1, 1),  "high"),
]

added_sav = 0
for name, target, current, monthly, tdate, priority in savings_data:
    if not _exists(SavingsGoal, user_id=UID, name=name):
        sg = SavingsGoal(
            user_id=UID,
            name=name,
            target_amount=float(target),
            current_amount=float(current),
            monthly_contribution=float(monthly),
            target_date=tdate,
            priority=priority,
            is_active=True,
        )
        db.add(sg)
        added_sav += 1

db.commit()
print(f"✓ Savings goals seeded ({added_sav} new)")


# ── 7. RECURRING BILLS ────────────────────────────────────────────────────────
bills_data = [
    # (name,                   amount,   due_day, category,       remind_days, frequency)
    ("House Rent (Iqbal)",      35000,    1,  "Rent",         3,  "monthly"),
    ("School Fees – Ali",        8000,    5,  "Education",    3,  "monthly"),
    ("WAPDA Electricity",        8000,   10,  "Utilities",    3,  "monthly"),
    ("SNGPL Gas",                3500,   15,  "Utilities",    2,  "monthly"),
    ("PTCL Broadband",           2500,   20,  "Utilities",    2,  "monthly"),
    ("Jazz Postpaid",            1500,   28,  "Mobile Bills", 2,  "monthly"),
    ("Health Insurance",         3000,   19,  "Insurance",    5,  "monthly"),
]

added_bill = 0
for name, amount, due_day, cat_name, remind, freq in bills_data:
    cat_id = cat_map.get(cat_name)
    if not _exists(RecurringBill, user_id=UID, name=name):
        bill = RecurringBill(
            user_id=UID,
            name=name,
            amount=float(amount),
            due_day=due_day,
            frequency=freq,
            category_id=cat_id,
            auto_remind_days_before=remind,
            is_active=True,
        )
        db.add(bill)
        added_bill += 1

db.commit()
print(f"✓ Recurring bills seeded ({added_bill} new)")


db.close()
print("\n✅ Seed complete. Login credentials:")
print("   Admin  → asad.admin@budget.pk  / Admin@1234")
print("   Demo   → hamza.iqbal@budget.pk / Hamza@1234")
