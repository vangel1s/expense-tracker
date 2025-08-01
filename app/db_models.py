from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, inspect
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.inspection import inspect

Base = declarative_base()

class BaseModel(Base):
    __abstract__ = True

    @classmethod
    def columns(cls):
        return [col.key for col in inspect(cls).mapper.column_attrs]

class Category(BaseModel):
    __tablename__ = "category"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

    expenses = relationship("Expense", back_populates="category")

class Expense(BaseModel):
    __tablename__ = "expense"
    id = Column(Integer, primary_key=True)
    expense_name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    recurring = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category_id = Column(Integer, ForeignKey("category.id"))
    category = relationship("Category", back_populates="expenses")

    def __init__(self, expense_name, amount, category=None, recurring=False):
        self.expense_name = expense_name
        self.amount = amount
        self.recurring = recurring
        self.category = category
