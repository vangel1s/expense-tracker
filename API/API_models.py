from pydantic import BaseModel
from enum import Enum
from datetime import datetime


class ExpenseBase(BaseModel):
    name: str
    amount: float
    category_name: str

class ExpenseRead(ExpenseBase):
    id: int
    updated_at: datetime

    class Config:
        orm_mode = True

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(BaseModel):
    expense_name: str | None = None
    amount: float | None = None
    category_name: str | None = None