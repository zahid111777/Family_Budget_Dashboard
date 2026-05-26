import requests
import json
import sys
import time

BASE = "http://127.0.0.1:8000"
TOKEN = None
HEADERS = {}
TESTS_PASSED = 0
TESTS_FAILED = 0
RUN_ID = str(int(time.time()))  # unique per test run


def test(name, method, url, expected_status=200, body=None, params=None):
    global TESTS_PASSED, TESTS_FAILED
    try:
        if method == "GET":
            r = requests.get(f"{BASE}{url}", headers=HEADERS, params=params)
        elif method == "POST":
            r = requests.post(f"{BASE}{url}", headers=HEADERS, json=body)
        elif method == "PUT":
            r = requests.put(f"{BASE}{url}", headers=HEADERS, json=body)
        elif method == "DELETE":
            r = requests.delete(f"{BASE}{url}", headers=HEADERS)

        if r.status_code == expected_status:
            TESTS_PASSED += 1
            print(f"  PASS: {name} [{r.status_code}]")
            try:
                return r.json()
            except:
                return r.content
        else:
            TESTS_FAILED += 1
            print(f"  FAIL: {name} - Expected {expected_status}, got {r.status_code}")
            try:
                print(f"        Response: {r.json()}")
            except:
                print(f"        Response: {r.text[:200]}")
            return None
    except Exception as e:
        TESTS_FAILED += 1
        print(f"  FAIL: {name} - Exception: {e}")
        return None


# ===== 1. AUTH TESTS =====
print("\n=== 1. AUTHENTICATION ===")

EMAIL = f"ahmed{RUN_ID}@test.com"

# Register
reg = test("Register User", "POST", "/auth/register", 200, {
    "full_name": "Ahmed Family",
    "email": EMAIL,
    "password": "Test123!",
    "household_name": "The Ahmed Family",
    "currency": "PKR"
})
if reg:
    print(f"        User ID: {reg['id']}, Name: {reg['full_name']}")

# Register duplicate
test("Register Duplicate (should fail)", "POST", "/auth/register", 400, {
    "full_name": "Test", "email": EMAIL, "password": "Test123!"
})

# Login
login = test("Login", "POST", "/auth/login", 200, {
    "email": EMAIL, "password": "Test123!"
})
if login:
    TOKEN = login["access_token"]
    HEADERS = {"Authorization": f"Bearer {TOKEN}"}
    print(f"        Token received: {TOKEN[:30]}...")

# Bad login
test("Bad Login", "POST", "/auth/login", 401, {
    "email": EMAIL, "password": "wrong"
})

# Profile
me = test("Get Profile", "GET", "/auth/me")
if me:
    print(f"        Profile: {me['full_name']} - {me['role']} - {me['currency']}")

# Update profile
test("Update Profile", "PUT", "/auth/me", 200, {
    "household_name": "Ahmed Household"
})

# ===== 2. CATEGORIES =====
print("\n=== 2. CATEGORIES ===")

cats = test("List Categories", "GET", "/categories")
if cats:
    print(f"        Default categories: {len(cats)}")
    for c in cats[:3]:
        print(f"          - {c['name']} ({c['category_type']}) {c['icon']}")

# Create custom category
new_cat = test("Create Category", "POST", "/categories", 200, {
    "name": "Subscriptions", "icon": "📱", "category_type": "expense", "color": "#FF5733"
})

# ===== 3. TRANSACTIONS =====
print("\n=== 3. TRANSACTIONS ===")

# Get category IDs
cats = test("Get Categories for IDs", "GET", "/categories")
cat_map = {c["name"]: c["id"] for c in cats} if cats else {}
groceries_id = cat_map.get("Groceries")
salary_id = cat_map.get("Salary")
transport_id = cat_map.get("Transport")
dining_id = cat_map.get("Dining Out")

# Add income
tx1 = test("Add Income", "POST", "/transactions", 200, {
    "category_id": salary_id, "transaction_type": "income",
    "amount": 150000, "description": "May Salary",
    "transaction_date": "2026-05-01", "payment_method": "bank_transfer"
})

# Add expenses
tx2 = test("Add Expense (Groceries)", "POST", "/transactions", 200, {
    "category_id": groceries_id, "transaction_type": "expense",
    "amount": 15000, "description": "Weekly groceries",
    "transaction_date": "2026-05-03", "payment_method": "cash"
})

tx3 = test("Add Expense (Transport)", "POST", "/transactions", 200, {
    "category_id": transport_id, "transaction_type": "expense",
    "amount": 5000, "description": "Fuel",
    "transaction_date": "2026-05-04", "payment_method": "debit_card"
})

tx4 = test("Add Expense (Dining)", "POST", "/transactions", 200, {
    "category_id": dining_id, "transaction_type": "expense",
    "amount": 8000, "description": "Family dinner out",
    "transaction_date": "2026-05-05", "payment_method": "credit_card"
})

# Negative income should fail
test("Negative Income (should fail)", "POST", "/transactions", 400, {
    "category_id": salary_id, "transaction_type": "income",
    "amount": -1000, "description": "Bad income",
    "transaction_date": "2026-05-06"
})

# List transactions
txs = test("List Transactions", "GET", "/transactions")
if txs:
    print(f"        Transactions: {len(txs)}")

# Filter by type
txs_income = test("Filter by Income", "GET", "/transactions?transaction_type=income")
if txs_income:
    print(f"        Income transactions: {len(txs_income)}")

# Update transaction
if tx2:
    test("Update Transaction", "PUT", f"/transactions/{tx2['id']}", 200, {
        "amount": 16000, "description": "Weekly groceries (updated)"
    })

# ===== 4. BUDGETS =====
print("\n=== 4. BUDGETS ===")

# Use unique month based on run to avoid duplicates
import random
budget_year = 2099

test("Create Budget (Groceries)", "POST", "/budgets", 200, {
    "category_id": groceries_id, "month": 5, "year": budget_year, "budgeted_amount": 20000
})

test("Create Budget (Transport)", "POST", "/budgets", 200, {
    "category_id": transport_id, "month": 5, "year": budget_year, "budgeted_amount": 8000
})

test("Create Budget (Dining)", "POST", "/budgets", 200, {
    "category_id": dining_id, "month": 5, "year": budget_year, "budgeted_amount": 10000
})

# Duplicate budget should fail
test("Duplicate Budget (should fail)", "POST", "/budgets", 400, {
    "category_id": groceries_id, "month": 5, "year": budget_year, "budgeted_amount": 25000
})

budgets = test("List Budgets", "GET", "/budgets", params={"month": 5, "year": budget_year})
if budgets:
    print(f"        Budgets: {len(budgets)}")

# Budget vs Actual
bva = test("Budget vs Actual", "GET", "/budgets/vs-actual", params={"month": 5, "year": budget_year})
if bva:
    for b in bva:
        print(f"        {b['category_name']}: {b['actual_amount']}/{b['budgeted_amount']} ({b['percentage']}%) - {b['status']}")

# ===== 5. SAVINGS GOALS =====
print("\n=== 5. SAVINGS GOALS ===")

goal = test("Create Savings Goal", "POST", "/savings", 200, {
    "name": "Emergency Fund", "target_amount": 500000,
    "current_amount": 50000, "monthly_contribution": 20000,
    "priority": "high"
})

goal2 = test("Create Savings Goal 2", "POST", "/savings", 200, {
    "name": "Vacation", "target_amount": 200000,
    "monthly_contribution": 10000, "target_date": "2026-12-31",
    "priority": "medium"
})

goals = test("List Goals", "GET", "/savings")
if goals:
    for g in goals:
        print(f"        {g['name']}: {g['current_amount']}/{g['target_amount']} ({g.get('progress_percentage', 0)}%)")

# Contribute
if goal:
    test("Contribute to Goal", "POST", f"/savings/{goal['id']}/contribute", 200, {"amount": 25000})

# Forecast
if goal:
    forecast = test("Savings Forecast", "GET", f"/savings/{goal['id']}/forecast")
    if forecast:
        print(f"        Forecast: {forecast}")

# ===== 6. BILLS =====
print("\n=== 6. RECURRING BILLS ===")

bill1 = test("Create Bill (Rent)", "POST", "/bills", 200, {
    "name": "Rent", "amount": 35000, "due_day": 1, "frequency": "monthly"
})

bill2 = test("Create Bill (Internet)", "POST", "/bills", 200, {
    "name": "Internet", "amount": 3500, "due_day": 15, "frequency": "monthly"
})

bill3 = test("Create Bill (Electricity)", "POST", "/bills", 200, {
    "name": "Electricity", "amount": 8000, "due_day": 20, "frequency": "monthly"
})

# Invalid due day
test("Invalid Due Day (should fail)", "POST", "/bills", 400, {
    "name": "Bad Bill", "amount": 1000, "due_day": 31
})

bills = test("List Bills", "GET", "/bills")
if bills:
    print(f"        Bills: {len(bills)}")

upcoming = test("Upcoming Bills", "GET", "/bills/upcoming", params={"days": 30})
if upcoming:
    for u in upcoming:
        print(f"        {u['name']}: {u['amount']} - Due: {u['due_date']} ({u['status']})")

# ===== 7. ANALYTICS =====
print("\n=== 7. ANALYTICS ===")

overview = test("Monthly Overview", "GET", "/analytics/overview", params={"month": 5, "year": 2026})
if overview:
    print(f"        Income: {overview['total_income']}, Expenses: {overview['total_expenses']}")
    print(f"        Surplus: {overview['surplus']}, Health: {overview['health_score']}")

health = test("Health Score", "GET", "/analytics/health-score")
if health:
    print(f"        Score: {health['score']} ({health['rating']})")

heatmap = test("Spending Heatmap", "GET", "/analytics/heatmap")
if heatmap:
    print(f"        Heatmap days: {len(heatmap)}")

anomalies = test("Anomalies", "GET", "/analytics/anomalies")
if anomalies:
    print(f"        Anomalies found: {len(anomalies)}")

# ===== 8. SETTINGS =====
print("\n=== 8. SETTINGS ===")

providers = test("Provider Status", "GET", "/settings/providers")
if providers:
    for p in providers:
        print(f"        {p['provider']}: {'Available' if p['available'] else 'Not Available'} - {p.get('model', 'N/A')}")

# Test LLM provider
llm_test = test("Test LLM Provider", "POST", "/settings/providers/test")
if llm_test:
    print(f"        LLM Test: {llm_test.get('status')} via {llm_test.get('provider', 'N/A')}")
    if llm_test.get('response'):
        print(f"        Response: {llm_test['response'][:100]}")

# ===== 9. EXPORT =====
print("\n=== 9. EXPORT ===")
pdf = test("Export PDF Report", "GET", "/export/report", params={"month": 5, "year": 2026})
if pdf:
    print(f"        PDF generated: {len(pdf)} bytes" if isinstance(pdf, bytes) else "        PDF response received")

# ===== 10. CSV IMPORT =====
print("\n=== 10. CSV IMPORT ===")
import io
csv_content = """date,description,amount
2026-05-01,Salary Payment,150000
2026-05-03,Grocery Store,-12000
2026-05-04,Gas Station,-3500
2026-05-05,Restaurant,-5000
2026-05-06,Online Shopping,-8500
2026-05-07,Pharmacy,-2000
2026-05-07,Pharmacy,-2000
"""
files = {"file": ("test_bank.csv", csv_content.encode(), "text/csv")}
try:
    r = requests.post(f"{BASE}/transactions/import", headers=HEADERS, files=files)
    if r.status_code == 200:
        TESTS_PASSED += 1
        result = r.json()
        print(f"  PASS: CSV Import [{r.status_code}]")
        print(f"        Imported: {result['imported_count']}, CSV dupes: {result['csv_duplicates_skipped']}, DB dupes: {result['db_duplicates_skipped']}")
    else:
        TESTS_FAILED += 1
        print(f"  FAIL: CSV Import - {r.status_code}: {r.text[:200]}")
except Exception as e:
    TESTS_FAILED += 1
    print(f"  FAIL: CSV Import - {e}")

# ===== 11. ADMIN =====
print("\n=== 11. ADMIN ===")

ADMIN_EMAIL = f"admin{RUN_ID}@test.com"

# Register admin user
test("Register Admin", "POST", "/auth/register", 200, {
    "full_name": "Admin User", "email": ADMIN_EMAIL, "password": "Admin123!"
})

# We need to manually set admin role via DB - skip for now
# Test without admin role
test("Admin Stats (should fail - not admin)", "GET", "/admin/stats", 403)

# ===== SUMMARY =====
print(f"\n{'='*50}")
print(f"RESULTS: {TESTS_PASSED} passed, {TESTS_FAILED} failed out of {TESTS_PASSED + TESTS_FAILED} tests")
print(f"{'='*50}")
