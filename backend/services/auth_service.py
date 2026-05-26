from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.category import Category
import os

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

DEFAULT_EXPENSE_CATEGORIES = [
    {"name": "Groceries", "icon": "🛒", "color": "#22C55E"},
    {"name": "Dining Out", "icon": "🍽️", "color": "#EF4444"},
    {"name": "Transport", "icon": "🚗", "color": "#3B82F6"},
    {"name": "Utilities", "icon": "💡", "color": "#EAB308"},
    {"name": "Rent", "icon": "🏠", "color": "#8B5CF6"},
    {"name": "Healthcare", "icon": "🏥", "color": "#EC4899"},
    {"name": "Education", "icon": "📚", "color": "#06B6D4"},
    {"name": "Entertainment", "icon": "🎬", "color": "#F97316"},
    {"name": "Shopping", "icon": "🛍️", "color": "#14B8A6"},
    {"name": "Personal Care", "icon": "💇", "color": "#A855F7"},
    {"name": "Insurance", "icon": "🛡️", "color": "#6366F1"},
    {"name": "Other", "icon": "📦", "color": "#6B7280"},
]

DEFAULT_INCOME_CATEGORIES = [
    {"name": "Salary", "icon": "💰", "color": "#22C55E"},
    {"name": "Freelance", "icon": "💻", "color": "#3B82F6"},
    {"name": "Investment", "icon": "📈", "color": "#EAB308"},
    {"name": "Other Income", "icon": "💵", "color": "#6B7280"},
]


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = decode_token(token)
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or deactivated")
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def seed_default_categories(db: Session, user_id: int):
    for cat in DEFAULT_EXPENSE_CATEGORIES:
        db.add(Category(
            user_id=user_id,
            name=cat["name"],
            icon=cat["icon"],
            category_type="expense",
            is_default=True,
            color=cat["color"],
        ))
    for cat in DEFAULT_INCOME_CATEGORIES:
        db.add(Category(
            user_id=user_id,
            name=cat["name"],
            icon=cat["icon"],
            category_type="income",
            is_default=True,
            color=cat["color"],
        ))
    db.commit()
