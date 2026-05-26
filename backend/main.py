from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)

# Create all tables
from models import User, Category, Transaction, Budget, SavingsGoal, RecurringBill
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Family Budget Dashboard API",
    description="AI-Powered Family Budget Management System",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from routers.auth import router as auth_router
from routers.transactions import router as transactions_router
from routers.categories import router as categories_router
from routers.budgets import router as budgets_router
from routers.savings import router as savings_router
from routers.bills import router as bills_router
from routers.analytics import router as analytics_router
from routers.insights import router as insights_router
from routers.export import router as export_router
from routers.settings import router as settings_router
from routers.admin import router as admin_router

app.include_router(auth_router)
app.include_router(transactions_router)
app.include_router(categories_router)
app.include_router(budgets_router)
app.include_router(savings_router)
app.include_router(bills_router)
app.include_router(analytics_router)
app.include_router(insights_router)
app.include_router(export_router)
app.include_router(settings_router)
app.include_router(admin_router)


@app.get("/")
def root():
    return {"message": "Family Budget Dashboard API", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
