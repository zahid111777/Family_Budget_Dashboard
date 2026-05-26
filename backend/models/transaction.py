from sqlalchemy import Column, Integer, String, Float, Boolean, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    transaction_type = Column(String, nullable=False)  # income | expense
    amount = Column(Float, nullable=False)
    description = Column(String, nullable=True)
    transaction_date = Column(Date, nullable=False)
    payment_method = Column(String, nullable=True)  # cash|bank_transfer|credit_card|debit_card|mobile_wallet|other
    is_recurring = Column(Boolean, default=False)
    tags = Column(Text, nullable=True)  # JSON array
    source = Column(String, default="manual")  # manual | csv_import
    transaction_hash = Column(String, nullable=True, index=True)  # for dedup
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
